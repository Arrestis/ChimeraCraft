//! Native stream lacer for Dolby TrueHD + AC-3.
//!
//! Blu-ray players expect a lossless TrueHD track to travel with a
//! compatibility core: either one interleaved `.thd+ac3` elementary stream
//! or two paired elementary streams with exact sync metadata. This module
//! implements both, with real AC-3 frame parsing and TrueHD block
//! splitting at major-sync boundaries (a major sync is always an access
//! unit boundary, so an AC-3 frame is never inserted inside a TrueHD AU).
//!
//! The AC-3 stream is the clock: every AC-3 frame is exactly 1536 samples
//! (32 ms at 48 kHz), so the lacer knows the program duration exactly
//! without decoding TrueHD. TrueHD block durations are distributed
//! proportionally over the program, which keeps the two streams in sync
//! for demuxers while leaving every encoded frame intact.

use serde::{Deserialize, Serialize};
use std::fmt;

pub const AC3_SAMPLES_PER_FRAME: u32 = 1536;
pub const TRUEHD_MAJOR_SYNC: [u8; 4] = [0xf8, 0x72, 0x4e, 0x1f];

/// Dolby Digital bitrates indexed by `frmsizecod >> 1` (kbps).
pub const AC3_BITRATES_KBPS: [u32; 19] = [
    32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384, 448, 512, 576, 640,
];

/// AC-3 sample rates indexed by `fscod`.
pub const AC3_SAMPLE_RATES: [u32; 3] = [48_000, 44_100, 32_000];

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Ac3Frame {
    pub offset: usize,
    pub len: usize,
    pub sample_rate: u32,
    pub bitrate_kbps: u32,
    pub samples: u32,
}

impl Ac3Frame {
    pub fn duration_ms(&self) -> f64 {
        self.samples as f64 * 1000.0 / self.sample_rate as f64
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct TrueHdBlock {
    pub offset: usize,
    pub len: usize,
    /// Starts with a TrueHD major sync header.
    pub major_sync: bool,
}

#[derive(Clone, Debug)]
pub enum LaceError {
    EmptyAc3,
    Ac3Gap { offset: usize },
    Ac3Truncated { offset: usize },
    NoTrueHdSync,
    UnsupportedAc3 { offset: usize, reason: String },
}

impl fmt::Display for LaceError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            LaceError::EmptyAc3 => write!(f, "The AC-3 core file has no frames."),
            LaceError::Ac3Gap { offset } => write!(
                f,
                "The AC-3 core has a gap or junk at byte {} - expected a 0x0B77 frame sync.",
                offset
            ),
            LaceError::Ac3Truncated { offset } => write!(
                f,
                "The AC-3 core ends in the middle of a frame starting at byte {}.",
                offset
            ),
            LaceError::NoTrueHdSync => write!(
                f,
                "No TrueHD major sync (F8724E1F) was found - is this really a TrueHD stream?"
            ),
            LaceError::UnsupportedAc3 { offset, reason } => write!(
                f,
                "The AC-3 frame at byte {} cannot be used: {}",
                offset, reason
            ),
        }
    }
}

impl std::error::Error for LaceError {}

/// Parse every AC-3 frame in `data`, requiring them back to back.
pub fn parse_ac3_frames(data: &[u8]) -> Result<Vec<Ac3Frame>, LaceError> {
    let mut frames = Vec::new();
    let mut off = 0usize;
    while off < data.len() {
        if off + 8 > data.len() {
            return Err(LaceError::Ac3Truncated { offset: off });
        }
        if data[off] != 0x0b || data[off + 1] != 0x77 {
            return Err(LaceError::Ac3Gap { offset: off });
        }
        let fscod = (data[off + 4] >> 6) & 0x03;
        let frmsizecod = data[off + 4] & 0x3f;
        let bsid = (data[off + 5] >> 3) & 0x1f;
        if fscod > 2 {
            return Err(LaceError::UnsupportedAc3 {
                offset: off,
                reason: format!("reserved sample-rate code {}", fscod),
            });
        }
        if bsid > 10 {
            return Err(LaceError::UnsupportedAc3 {
                offset: off,
                reason: format!("bitstream id {} is E-AC-3/other, not plain AC-3", bsid),
            });
        }
        let idx = (frmsizecod >> 1) as usize;
        if idx >= AC3_BITRATES_KBPS.len() {
            return Err(LaceError::UnsupportedAc3 {
                offset: off,
                reason: format!("reserved frame size code {}", frmsizecod),
            });
        }
        let sample_rate = AC3_SAMPLE_RATES[fscod as usize];
        let bitrate = AC3_BITRATES_KBPS[idx];
        // Exact size in bytes at this rate, rounded up to the even word count.
        let bytes = (bitrate as u64 * 1000 * AC3_SAMPLES_PER_FRAME as u64)
            / (sample_rate as u64 * 8);
        let len = ((bytes + 1) & !1) as usize;
        if off + len > data.len() {
            return Err(LaceError::Ac3Truncated { offset: off });
        }
        frames.push(Ac3Frame {
            offset: off,
            len,
            sample_rate,
            bitrate_kbps: bitrate,
            samples: AC3_SAMPLES_PER_FRAME,
        });
        off += len;
    }
    if frames.is_empty() {
        return Err(LaceError::EmptyAc3);
    }
    Ok(frames)
}

/// Split a TrueHD stream into blocks that each start at a major sync.
/// Everything before the first major sync (rare, but legal padding) is
/// folded into the first block so no byte is lost.
pub fn split_truehd_blocks(data: &[u8]) -> Result<Vec<TrueHdBlock>, LaceError> {
    let mut syncs: Vec<usize> = Vec::new();
    let mut i = 0usize;
    while i + 4 <= data.len() {
        if data[i..i + 4] == TRUEHD_MAJOR_SYNC {
            syncs.push(i);
            i += 4;
        } else {
            i += 1;
        }
    }
    if syncs.is_empty() {
        return Err(LaceError::NoTrueHdSync);
    }
    if syncs[0] > 0 {
        syncs[0] = 0;
    }
    // Drop duplicates caused by overlapping matches (impossible for this
    // pattern, but be defensive) and build spans.
    syncs.dedup();
    let mut blocks = Vec::new();
    for (n, &start) in syncs.iter().enumerate() {
        let end = syncs.get(n + 1).copied().unwrap_or(data.len());
        if end > start {
            blocks.push(TrueHdBlock {
                offset: start,
                len: end - start,
                major_sync: data[start..start + 4] == TRUEHD_MAJOR_SYNC,
            });
        }
    }
    Ok(blocks)
}

/// One entry of the paired-stream sync map.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct SyncPoint {
    pub ac3_frame: u32,
    pub time_ms: f64,
    pub ac3_offset: u64,
    pub truehd_block: u32,
    pub truehd_offset: u64,
    pub truehd_time_ms: f64,
}

#[derive(Clone, Debug, Default)]
pub struct LacedOutput {
    /// The interleaved `.thd+ac3` bytes (empty in paired mode).
    pub laced: Vec<u8>,
    /// Paired elementary streams (empty in interleaved mode).
    pub truehd: Vec<u8>,
    pub ac3: Vec<u8>,
    pub sync_map: Vec<SyncPoint>,
    pub program_ms: f64,
    pub warnings: Vec<String>,
}

/// Interleave TrueHD blocks and AC-3 frames, preserving every byte of both
/// inputs in order. Returns the `.thd+ac3` stream plus the sync map.
pub fn lace_interleaved(truehd: &[u8], ac3: &[u8]) -> Result<LacedOutput, LaceError> {
    let ac3_frames = parse_ac3_frames(ac3)?;
    let blocks = split_truehd_blocks(truehd)?;
    let program_ms: f64 = ac3_frames.iter().map(|f| f.duration_ms()).sum();
    let total_thd: usize = blocks.iter().map(|b| b.len).sum();
    let mut warnings = Vec::new();
    if total_thd == 0 {
        warnings.push("The TrueHD stream is empty.".into());
    }
    // Proportional block durations, corrected so the last block ends
    // exactly at the AC-3 program end.
    let mut block_end_ms: Vec<f64> = Vec::with_capacity(blocks.len());
    let mut acc = 0usize;
    for b in &blocks {
        acc += b.len;
        let t = if total_thd == 0 {
            0.0
        } else {
            program_ms * acc as f64 / total_thd as f64
        };
        block_end_ms.push(t);
    }
    if let Some(last) = block_end_ms.last_mut() {
        *last = program_ms;
    }

    let mut out: Vec<u8> = Vec::with_capacity(truehd.len() + ac3.len());
    let mut sync_map: Vec<SyncPoint> = Vec::new();
    let mut bi = 0usize;
    let mut ai = 0usize;
    let mut ac3_time = 0.0f64;
    let mut block_start_ms = 0.0f64;
    while bi < blocks.len() || ai < ac3_frames.len() {
        let next_ac3 = ac3_frames.get(ai).map(|_| ac3_time).unwrap_or(f64::MAX);
        let next_block_end = block_end_ms.get(bi).copied().unwrap_or(f64::MAX);
        if bi < blocks.len() && next_block_end <= next_ac3 {
            let b = &blocks[bi];
            out.extend_from_slice(&truehd[b.offset..b.offset + b.len]);
            block_start_ms = next_block_end;
            bi += 1;
        } else if ai < ac3_frames.len() {
            let f = &ac3_frames[ai];
            let thd_offset = out.len() as u64;
            out.extend_from_slice(&ac3[f.offset..f.offset + f.len]);
            sync_map.push(SyncPoint {
                ac3_frame: ai as u32,
                time_ms: ac3_time,
                ac3_offset: f.offset as u64,
                truehd_block: bi.saturating_sub(1) as u32,
                truehd_offset: thd_offset,
                truehd_time_ms: block_start_ms,
            });
            ac3_time += f.duration_ms();
            ai += 1;
        } else {
            break;
        }
    }
    // Anything left (shouldn't happen because the last block ends at the
    // program end) is appended so no byte is silently dropped.
    while bi < blocks.len() {
        let b = &blocks[bi];
        out.extend_from_slice(&truehd[b.offset..b.offset + b.len]);
        bi += 1;
    }
    Ok(LacedOutput {
        laced: out,
        truehd: Vec::new(),
        ac3: Vec::new(),
        sync_map,
        program_ms,
        warnings,
    })
}

/// Paired-stream mode: keep TrueHD and AC-3 separate and emit the exact
/// sync map (AC-3 frame -> time -> TrueHD block) for downstream muxing.
pub fn lace_paired(truehd: &[u8], ac3: &[u8]) -> Result<LacedOutput, LaceError> {
    let ac3_frames = parse_ac3_frames(ac3)?;
    let blocks = split_truehd_blocks(truehd)?;
    let program_ms: f64 = ac3_frames.iter().map(|f| f.duration_ms()).sum();
    let total_thd: usize = blocks.iter().map(|b| b.len).sum();
    let mut sync_map = Vec::new();
    let mut acc = 0usize;
    let mut bi = 0usize;
    let mut ac3_time = 0.0f64;
    for (i, f) in ac3_frames.iter().enumerate() {
        // Advance to the TrueHD block whose byte share covers this time.
        let target_ms = ac3_time;
        while bi + 1 < blocks.len() {
            let next: usize = acc + blocks[bi].len;
            let next_ms = program_ms * next as f64 / total_thd.max(1) as f64;
            if next_ms <= target_ms {
                acc = next;
                bi += 1;
            } else {
                break;
            }
        }
        sync_map.push(SyncPoint {
            ac3_frame: i as u32,
            time_ms: ac3_time,
            ac3_offset: f.offset as u64,
            truehd_block: bi as u32,
            truehd_offset: blocks[bi].offset as u64,
            truehd_time_ms: program_ms * acc as f64 / total_thd.max(1) as f64,
        });
        ac3_time += f.duration_ms();
    }
    Ok(LacedOutput {
        laced: Vec::new(),
        truehd: truehd.to_vec(),
        ac3: ac3.to_vec(),
        sync_map,
        program_ms,
        warnings: Vec::new(),
    })
}

/// Write the sync map as a small CSV next to the paired streams.
pub fn sync_map_csv(points: &[SyncPoint]) -> String {
    let mut s = String::from("ac3_frame,time_ms,ac3_offset,truehd_block,truehd_offset,truehd_time_ms\n");
    for p in points {
        s.push_str(&format!(
            "{},{:.3},{},{},{},{:.3}\n",
            p.ac3_frame, p.time_ms, p.ac3_offset, p.truehd_block, p.truehd_offset, p.truehd_time_ms
        ));
    }
    s
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ac3_frame(bitrate_code: u8) -> Vec<u8> {
        // sync + crc1 + fscod/frmsizecod + bsid + padding
        let mut h = vec![0x0b, 0x77, 0x00, 0x00, (0b00 << 6) | bitrate_code, 0x40];
        let idx = (bitrate_code >> 1) as usize;
        let bytes = (AC3_BITRATES_KBPS[idx] as u64 * 1000 * 1536) / (48_000 * 8);
        let len = ((bytes + 1) & !1) as usize;
        h.resize(len, 0);
        h
    }

    fn truehd_block(len: usize) -> Vec<u8> {
        let mut b = TRUEHD_MAJOR_SYNC.to_vec();
        b.resize(len, 0xaa);
        b
    }

    #[test]
    fn ac3_frames_parse_exactly() {
        let mut data = Vec::new();
        for _ in 0..3 {
            data.extend(ac3_frame(36)); // 640 kbps
        }
        let frames = parse_ac3_frames(&data).unwrap();
        assert_eq!(frames.len(), 3);
        assert_eq!(frames[0].len, 2560);
        assert_eq!(frames[0].bitrate_kbps, 640);
        assert!((frames[0].duration_ms() - 32.0).abs() < 1e-9);
    }

    #[test]
    fn ac3_garbage_is_reported_not_ignored() {
        let mut data = ac3_frame(36);
        data.extend([0u8; 32]);
        match parse_ac3_frames(&data) {
            Err(LaceError::Ac3Gap { .. }) => {}
            other => panic!("expected a gap error, got {:?}", other),
        }
    }

    #[test]
    fn truehd_blocks_split_at_major_syncs() {
        let mut data = truehd_block(100);
        data.extend(truehd_block(50));
        data.extend(truehd_block(70));
        let blocks = split_truehd_blocks(&data).unwrap();
        assert_eq!(blocks.len(), 3);
        assert_eq!(blocks[0].len, 100);
        assert_eq!(blocks[2].len, 70);
        assert!(blocks.iter().all(|b| b.major_sync));
    }

    #[test]
    fn interleaving_preserves_both_streams_in_order() {
        let ac3 = [ac3_frame(36), ac3_frame(36), ac3_frame(36), ac3_frame(36)].concat();
        let mut thd = Vec::new();
        for n in 0..8 {
            thd.extend(truehd_block(200 + n));
        }
        let out = lace_interleaved(&thd, &ac3).unwrap();
        assert!((out.program_ms - 128.0).abs() < 1e-6);
        // remove AC3 frames, the TrueHD bytes must still be in order
        let mut stripped = out.laced.clone();
        for f in parse_ac3_frames(&ac3).unwrap().iter().rev() {
            let start = find_nth_ac3(&stripped, 0).unwrap();
            stripped.drain(start..start + f.len);
        }
        assert_eq!(stripped, thd);
        assert_eq!(out.sync_map.len(), 4);
        assert!(out.sync_map[0].time_ms < out.sync_map[3].time_ms);
    }

    fn find_nth_ac3(data: &[u8], _n: usize) -> Option<usize> {
        data.windows(2).position(|w| w == [0x0b, 0x77])
    }

    #[test]
    fn paired_mode_keeps_streams_separate_and_maps_sync() {
        let ac3 = [ac3_frame(36), ac3_frame(36)].concat();
        let thd = [truehd_block(300), truehd_block(100)].concat();
        let out = lace_paired(&thd, &ac3).unwrap();
        assert!(out.laced.is_empty());
        assert_eq!(out.truehd, thd);
        assert_eq!(out.ac3, ac3);
        assert_eq!(out.sync_map.len(), 2);
        assert_eq!(out.sync_map[0].ac3_offset, 0);
        assert_eq!(out.sync_map[1].ac3_offset, 2560);
        let csv = sync_map_csv(&out.sync_map);
        assert!(csv.starts_with("ac3_frame,time_ms"));
        assert_eq!(csv.lines().count(), 3);
    }

    #[test]
    fn missing_truehd_sync_is_an_error() {
        let ac3 = ac3_frame(36);
        match lace_interleaved(&[0u8; 100], &ac3) {
            Err(LaceError::NoTrueHdSync) => {}
            other => panic!("expected NoTrueHdSync, got {:?}", other),
        }
    }
}
