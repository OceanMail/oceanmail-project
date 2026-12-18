//! Sizing prototype (Tyrol, 2026-12-11): OCP 0.3 broadcast shard layer over
//! reed-solomon-simd, pinned to the low-rate codec so repair index i is the
//! same shard whatever recovery_count either side picks. Not production code.
//!
//! Frame = 13-byte header + T=28-byte shard = one 41-byte Mercury frame.
//! Header: ver/flags(1) | item tag(8, first 8 bytes of OCP fingerprint) |
//!         K(2, BE) | index(2, BE; < K original, >= K repair index-K)
//! Item length is not on the wire per frame: the last original shard carries
//! the padded tail, and the decoded item starts with its own length (u32 BE).

use reed_solomon_simd::engine::DefaultEngine;
use reed_solomon_simd::rate::{LowRateDecoder, LowRateEncoder, RateDecoder, RateEncoder};
use std::collections::HashMap;

pub const FRAME: usize = 41;
pub const HDR: usize = 13;
pub const T: usize = FRAME - HDR; // 28, even as GF(2^16) needs
pub const VERSION: u8 = 1;
/// Largest repair index budget for a given K (low-rate codec limit).
pub fn max_repair(k: usize) -> usize { 65536 - k.next_power_of_two() }

#[derive(Debug, PartialEq)]
pub enum Error { TooLarge, BadFrame, Codec(String) }

pub struct Header { pub tag: [u8; 8], pub k: u16, pub index: u16 }

impl Header {
    pub fn write(&self, out: &mut [u8]) {
        out[0] = VERSION;
        out[1..9].copy_from_slice(&self.tag);
        out[9..11].copy_from_slice(&self.k.to_be_bytes());
        out[11..13].copy_from_slice(&self.index.to_be_bytes());
    }
    pub fn parse(f: &[u8]) -> Result<Header, Error> {
        if f.len() != FRAME || f[0] != VERSION { return Err(Error::BadFrame); }
        let k = u16::from_be_bytes([f[9], f[10]]);
        let index = u16::from_be_bytes([f[11], f[12]]);
        if k == 0 || k as usize > 32768 || index as usize >= k as usize + max_repair(k as usize) {
            return Err(Error::BadFrame);
        }
        Ok(Header { tag: f[1..9].try_into().unwrap(), k, index })
    }
}

/// Sender side: one item, any frame index on demand (pass policy picks which).
pub struct ItemEncoder { tag: [u8; 8], originals: Vec<Vec<u8>>, repair: Vec<Vec<u8>> }

impl ItemEncoder {
    /// `repair_budget`: how many repair shards to precompute (all passes).
    pub fn new(fingerprint: &[u8; 16], item: &[u8], repair_budget: usize) -> Result<Self, Error> {
        let mut body = (item.len() as u32).to_be_bytes().to_vec();
        body.extend_from_slice(item);
        let k = body.len().div_ceil(T);
        if k > 32768 || repair_budget == 0 || repair_budget > max_repair(k) { return Err(Error::TooLarge); }
        body.resize(k * T, 0);
        let originals: Vec<Vec<u8>> = body.chunks(T).map(<[u8]>::to_vec).collect();
        let mut enc = LowRateEncoder::new(k, repair_budget, T, DefaultEngine::new(), None)
            .map_err(|e| Error::Codec(e.to_string()))?;
        for s in &originals { enc.add_original_shard(s).map_err(|e| Error::Codec(e.to_string()))?; }
        let repair = enc.encode().map_err(|e| Error::Codec(e.to_string()))?
            .recovery_iter().map(<[u8]>::to_vec).collect();
        Ok(ItemEncoder { tag: fingerprint[..8].try_into().unwrap(), originals, repair })
    }
    pub fn k(&self) -> usize { self.originals.len() }
    /// Frame for global index i (0..K originals, K.. repairs).
    pub fn frame(&self, i: usize) -> Option<[u8; FRAME]> {
        let k = self.k();
        let shard = if i < k { &self.originals[i] } else { self.repair.get(i - k)? };
        let mut f = [0u8; FRAME];
        Header { tag: self.tag, k: k as u16, index: i as u16 }.write(&mut f);
        f[HDR..].copy_from_slice(shard);
        Some(f)
    }
    /// Pass policy: pass 0 sends originals + ratio*K repairs; pass p>0 sends
    /// fresh repairs only, so a receiver gains from every pass it hears.
    pub fn pass(&self, p: usize, ratio_pct: usize) -> Vec<[u8; FRAME]> {
        let k = self.k();
        let per = (k * ratio_pct).div_ceil(100).max(1);
        let range = if p == 0 { 0..k + per } else { let s = k + per + (p - 1) * (k + per); s..s + k + per };
        range.filter_map(|i| self.frame(i)).collect()
    }
}

/// Receiver side: collects frames for many items, decodes each at K shards.
#[derive(Default)]
pub struct Assembler { items: HashMap<[u8; 8], Partial>, pub max_items: usize }

struct Partial { k: usize, originals: HashMap<usize, Vec<u8>>, repair: HashMap<usize, Vec<u8>>, max_repair_idx: usize }

pub enum Event { Pending { have: usize, need: usize }, Duplicate, Complete(Vec<u8>) }

impl Assembler {
    pub fn push(&mut self, f: &[u8]) -> Result<Event, Error> {
        let h = Header::parse(f)?;
        let k = h.k as usize;
        if !self.items.contains_key(&h.tag) && self.max_items > 0 && self.items.len() >= self.max_items {
            return Err(Error::TooLarge); // caller evicts by age; kept out of the sizing count
        }
        let p = self.items.entry(h.tag).or_insert_with(|| Partial { k, originals: HashMap::new(), repair: HashMap::new(), max_repair_idx: 0 });
        if p.k != k { return Err(Error::BadFrame); } // tag collision or forged frame
        let i = h.index as usize;
        let shard = f[HDR..].to_vec();
        let fresh = if i < k { p.originals.insert(i, shard).is_none() } else {
            p.max_repair_idx = p.max_repair_idx.max(i - k);
            p.repair.insert(i - k, shard).is_none()
        };
        if !fresh { return Ok(Event::Duplicate); }
        let have = p.originals.len() + p.repair.len();
        if have < k { return Ok(Event::Pending { have, need: k }); }
        let p = self.items.remove(&h.tag).unwrap();
        decode(p).map(Event::Complete)
    }
}

fn decode(p: Partial) -> Result<Vec<u8>, Error> {
    let k = p.k;
    let mut body = vec![0u8; k * T];
    if p.originals.len() < k {
        let c = |e: reed_solomon_simd::Error| Error::Codec(e.to_string());
        let mut d = LowRateDecoder::new(k, p.max_repair_idx + 1, T, DefaultEngine::new(), None).map_err(c)?;
        for (i, s) in &p.originals { d.add_original_shard(*i, s).map_err(c)?; }
        for (i, s) in &p.repair { d.add_recovery_shard(*i, s).map_err(c)?; }
        let r = d.decode().map_err(c)?;
        for (i, s) in r.restored_original_iter() { body[i * T..(i + 1) * T].copy_from_slice(s); }
    }
    for (i, s) in &p.originals { body[i * T..(i + 1) * T].copy_from_slice(s); }
    let n = u32::from_be_bytes(body[..4].try_into().unwrap()) as usize;
    if n > body.len() - 4 { return Err(Error::BadFrame); }
    // Caller must still check the full 16-byte OCP fingerprint (and signature) of the item.
    Ok(body[4..4 + n].to_vec())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn item(n: usize) -> Vec<u8> { (0..n).map(|i| (i * 31 + 7) as u8).collect() }

    #[test]
    fn roundtrip_any_k_frames_across_passes() {
        let it = item(2000);
        let e = ItemEncoder::new(&[9; 16], &it, 4000).unwrap();
        let k = e.k();
        let mut all: Vec<_> = (0..4).flat_map(|p| e.pass(p, 50)).collect();
        // keep every 5th frame only (80% loss), drawn from all passes
        all = all.into_iter().step_by(5).collect();
        assert!(all.len() >= k);
        let mut a = Assembler::default();
        let mut out = None;
        for f in &all { if let Event::Complete(v) = a.push(f).unwrap() { out = Some(v); break; } }
        assert_eq!(out.unwrap(), it);
    }

    #[test]
    fn originals_only_fast_path_and_duplicates() {
        let it = item(100);
        let e = ItemEncoder::new(&[1; 16], &it, 8).unwrap();
        let mut a = Assembler::default();
        let f0 = e.frame(0).unwrap();
        assert!(matches!(a.push(&f0).unwrap(), Event::Pending { .. }));
        assert!(matches!(a.push(&f0).unwrap(), Event::Duplicate));
        let mut done = None;
        for i in 1..e.k() { if let Event::Complete(v) = a.push(&e.frame(i).unwrap()).unwrap() { done = Some(v); } }
        assert_eq!(done.unwrap(), it);
    }

    #[test]
    fn rejects_bad_frames() {
        let mut a = Assembler::default();
        assert_eq!(a.push(&[0u8; 40]).err(), Some(Error::BadFrame));
        let mut f = ItemEncoder::new(&[2; 16], &item(50), 4).unwrap().frame(0).unwrap();
        f[0] = 9;
        assert_eq!(a.push(&f).err(), Some(Error::BadFrame));
    }

    #[test]
    fn too_large_is_refused() {
        assert!(ItemEncoder::new(&[3; 16], &item(32768 * T), 1).is_err());
    }
}
