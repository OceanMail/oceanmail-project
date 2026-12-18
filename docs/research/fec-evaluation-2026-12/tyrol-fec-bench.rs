// FEC fit bench for OCP 0.3 HF broadcast (Tyrol, 2026-12-11). Scratch only.
mod bcast;
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use std::time::Instant;

struct Counting;
static CUR: AtomicUsize = AtomicUsize::new(0);
static PEAK: AtomicUsize = AtomicUsize::new(0);
unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        let p = unsafe { System.alloc(l) };
        let c = CUR.fetch_add(l.size(), Relaxed) + l.size();
        PEAK.fetch_max(c, Relaxed);
        p
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        unsafe { System.dealloc(p, l) };
        CUR.fetch_sub(l.size(), Relaxed);
    }
}
#[global_allocator]
static A: Counting = Counting;
fn peak_reset() -> usize { let c = CUR.load(Relaxed); PEAK.store(c, Relaxed); c }
fn peak_since(base: usize) -> usize { PEAK.load(Relaxed) - base }

// xorshift
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 { let mut x = self.0; x ^= x << 13; x ^= x >> 7; x ^= x << 17; self.0 = x; x }
    fn below(&mut self, n: usize) -> usize { (self.next() % n as u64) as usize }
    fn shuffle<T>(&mut self, v: &mut [T]) { for i in (1..v.len()).rev() { let j = self.below(i + 1); v.swap(i, j); } }
}

fn data(n: usize, r: &mut Rng) -> Vec<u8> { (0..n).map(|_| r.next() as u8).collect() }

fn rs_roundtrip(item: &[u8], t: usize, r_cnt: usize, rng: &mut Rng) -> (f64, f64, usize, usize) {
    use reed_solomon_simd::{ReedSolomonDecoder, ReedSolomonEncoder};
    let k = item.len().div_ceil(t);
    let mut shards: Vec<Vec<u8>> = item.chunks(t).map(|c| { let mut v = c.to_vec(); v.resize(t, 0); v }).collect();
    let b = peak_reset();
    let t0 = Instant::now();
    let mut enc = ReedSolomonEncoder::new(k, r_cnt, t).unwrap();
    for s in &shards { enc.add_original_shard(s).unwrap(); }
    let res = enc.encode().unwrap();
    let rec: Vec<Vec<u8>> = res.recovery_iter().map(|s| s.to_vec()).collect();
    drop(res); drop(enc);
    let enc_t = t0.elapsed().as_secs_f64();
    let enc_mem = peak_since(b);
    // receiver hears exactly K shards: worst case = as few originals as possible
    let mut idx: Vec<usize> = (0..k + r_cnt).collect();
    rng.shuffle(&mut idx);
    idx.truncate(k);
    let b = peak_reset();
    let t0 = Instant::now();
    let mut dec = ReedSolomonDecoder::new(k, r_cnt, t).unwrap();
    for &i in &idx { if i < k { dec.add_original_shard(i, &shards[i]).unwrap(); } else { dec.add_recovery_shard(i - k, &rec[i - k]).unwrap(); } }
    let out = dec.decode().unwrap();
    for (i, s) in out.restored_original_iter() { assert_eq!(s, &shards[i][..]); }
    drop(out); drop(dec);
    let dec_t = t0.elapsed().as_secs_f64();
    let dec_mem = peak_since(b);
    shards.clear();
    (enc_t, dec_t, enc_mem, dec_mem)
}

fn rq_roundtrip(item0: &[u8], t: u16, r_cnt: u32, rng: &mut Rng) -> (f64, f64, usize, usize) {
    let mut item = item0.to_vec(); item.resize(item0.len().div_ceil(t as usize) * t as usize, 0); let item = &item[..];
    use raptorq::{ObjectTransmissionInformation as Oti, SourceBlockDecoder, SourceBlockEncoder};
    let oti = Oti::new(item.len() as u64, t, 1, 1, 1);
    let b = peak_reset();
    let t0 = Instant::now();
    let enc = SourceBlockEncoder::new(0, &oti, item);
    let mut pk = enc.source_packets();
    pk.extend(enc.repair_packets(0, r_cnt));
    drop(enc);
    let enc_t = t0.elapsed().as_secs_f64();
    let enc_mem = peak_since(b);
    let k = item.len().div_ceil(t as usize);
    rng.shuffle(&mut pk);
    pk.truncate(k + 2);
    let b = peak_reset();
    let t0 = Instant::now();
    let mut dec = SourceBlockDecoder::new(0, &oti, item.len() as u64);
    let out = dec.decode(pk).expect("rq decode");
    assert_eq!(out, item);
    let dec_t = t0.elapsed().as_secs_f64();
    drop(dec);
    let dec_mem = peak_since(b);
    (enc_t, dec_t, enc_mem, dec_mem)
}

fn rq_fail_rate(k_bytes: usize, t: u16, extra: usize, trials: usize, rng: &mut Rng) -> f64 {
    use raptorq::{ObjectTransmissionInformation as Oti, SourceBlockDecoder, SourceBlockEncoder};
    let item = data(k_bytes.div_ceil(t as usize) * t as usize, rng);
    let oti = Oti::new(item.len() as u64, t, 1, 1, 1);
    let enc = SourceBlockEncoder::new(0, &oti, &item);
    let k = item.len().div_ceil(t as usize);
    let mut all = enc.source_packets();
    all.extend(enc.repair_packets(0, (4 * k) as u32));
    let mut fails = 0;
    for _ in 0..trials {
        let mut pk = all.clone();
        rng.shuffle(&mut pk);
        pk.truncate(k + extra);
        let mut dec = SourceBlockDecoder::new(0, &oti, item.len() as u64);
        if dec.decode(pk).is_none() { fails += 1; }
    }
    fails as f64 / trials as f64
}

fn main() {
    let mut rng = Rng(0x9E3779B97F4A7C15);
    let args: Vec<String> = std::env::args().collect();
    let quick = args.iter().any(|a| a == "quick");

    // 1. Are RS recovery shards stable when recovery_count changes? (needed for "new repair indices each pass")
    {
        use reed_solomon_simd::ReedSolomonEncoder;
        let item = data(74 * 28, &mut rng);
        let get = |r: usize| -> Vec<Vec<u8>> {
            let mut e = ReedSolomonEncoder::new(74, r, 28).unwrap();
            for c in item.chunks(28) { e.add_original_shard(c).unwrap(); }
            e.encode().unwrap().recovery_iter().map(|s| s.to_vec()).collect()
        };
        let a = get(10); let b = get(74); let c = get(1000); let d = get(60000);
        let same = |x: &Vec<Vec<u8>>, y: &Vec<Vec<u8>>, n| (0..n).all(|i| x[i] == y[i]);
        println!("RS stability K=74: R10 vs R74 first10 same={} ; R74 vs R1000 first74 same={} ; R1000 vs R60000 first1000 same={}",
            same(&a, &b, 10), same(&b, &c, 74), same(&c, &d, 1000));
    }

    // 1b. Pinned low-rate: stable across R, and decoder R may differ from encoder R?
    {
        use reed_solomon_simd::engine::DefaultEngine;
        use reed_solomon_simd::rate::{LowRateDecoder, LowRateEncoder, RateDecoder, RateEncoder};
        let k = 74; let t = 28;
        let item = data(k * t, &mut rng);
        let enc_r = |r: usize| -> (Vec<Vec<u8>>, f64) {
            let t0 = Instant::now();
            let mut e = LowRateEncoder::new(k, r, t, DefaultEngine::new(), None).unwrap();
            for c in item.chunks(t) { e.add_original_shard(c).unwrap(); }
            let v = e.encode().unwrap().recovery_iter().map(|s| s.to_vec()).collect();
            (v, t0.elapsed().as_secs_f64())
        };
        let (a, _) = enc_r(10); let (b, _) = enc_r(74); let (c, _) = enc_r(1000); let (d, td) = enc_r(65536 - 128);
        let same = |x: &Vec<Vec<u8>>, y: &Vec<Vec<u8>>, n| (0..n).all(|i| x[i] == y[i]);
        println!("LowRate stability K=74: R10/R74 {} R74/R1000 {} R1000/R65408 {} ; encode all 65408 repair shards: {:.1} ms",
            same(&a, &b, 10), same(&b, &c, 74), same(&c, &d, 1000), td * 1e3);
        // decode using only repair shards 40000..40074 from the R=65408 run, with decoder built for R=40074
        let mut dd = LowRateDecoder::new(k, 40074, t, DefaultEngine::new(), None).unwrap();
        for i in 40000..40074 { dd.add_recovery_shard(i, &d[i]).unwrap(); }
        let out = dd.decode().unwrap();
        let ok = (0..k).all(|i| out.restored_original(i).unwrap() == &item[i * t..(i + 1) * t]);
        println!("LowRate decode with R_dec(40074) != R_enc(65408), only repair 40000..40073: ok={ok}");
        let mut dd = LowRateDecoder::new(k, 65408, t, DefaultEngine::new(), None).unwrap();
        for i in 0..74 { dd.add_recovery_shard(i, &b[i]).unwrap(); }
        let out = dd.decode().unwrap();
        let ok = (0..k).all(|i| out.restored_original(i).unwrap() == &item[i * t..(i + 1) * t]);
        println!("LowRate decode with R_dec(65408), shards from R_enc(74): ok={ok}");
    }

    // 2. Timing + heap, T=28 (41-byte Mercury frame minus 13-byte header) and T=64
    println!("\ncodec,T,item_bytes,K,R,enc_ms,dec_ms,enc_heap_KiB,dec_heap_KiB");
    let sizes: &[usize] = if quick { &[2048, 16384] } else { &[512, 2048, 8192, 16384, 65536, 262144] };
    for &t in &[28usize, 64] {
        for &n in sizes {
            let item = data(n, &mut rng);
            let k = n.div_ceil(t);
            for &mult in &[1usize, 4] {
                let r = (k * mult).min(32768);
                let reps = 5;
                let mut best = (f64::MAX, f64::MAX, 0, 0);
                for _ in 0..reps { let x = rs_roundtrip(&item, t, r, &mut rng); best = (best.0.min(x.0), best.1.min(x.1), x.2, x.3); }
                println!("rs-simd,{t},{n},{k},{r},{:.3},{:.3},{},{}", best.0 * 1e3, best.1 * 1e3, best.2 / 1024, best.3 / 1024);
                if k <= 9000 {
                    let mut best = (f64::MAX, f64::MAX, 0, 0);
                    for _ in 0..reps { let x = rq_roundtrip(&item, t as u16, r as u32, &mut rng); best = (best.0.min(x.0), best.1.min(x.1), x.2, x.3); }
                    println!("raptorq,{t},{n},{k},{r},{:.3},{:.3},{},{}", best.0 * 1e3, best.1 * 1e3, best.2 / 1024, best.3 / 1024);
                }
            }
        }
    }

    // 3. RaptorQ reception overhead: P(fail) receiving exactly K+e random symbols. RS is MDS: 0 at e=0.
    let trials = if quick { 300 } else { 3000 };
    println!("\nraptorq decode failure rate (T=28), {trials} trials each");
    for &n in &[560usize, 2072, 16384] {
        let k = n.div_ceil(28);
        let f: Vec<String> = (0..3).map(|e| format!("K+{e}: {:.4}", rq_fail_rate(n, 28, e, trials, &mut rng))).collect();
        println!("K={k}: {}", f.join("  "));
    }
}
