# Checklist montage/shot

Đây là danh mục đầy đủ. Khởi tạo shot mới bằng `--from-template`, thêm `--session <id>` để chọn phạm vi theo phiên. Dùng `--sync-checklist` sau khi Critic duyệt proof. Gate tổng hợp cần đủ các mục `must_pass` áp dụng.

## Gate tổng hợp

- [ ] `QA-PLANNER` — QA tổng hợp planner · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `QA-ENV` — QA tổng hợp env_agent · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `QA-CAMERA` — QA tổng hợp camera_layout_agent · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `QA-ANIMATION` — QA tổng hợp character_animation_agent · gate_owner: `character_animation_agent` · proof: `<proof_uri>`
- [ ] `QA-CRITIC` — QA tổng hợp editor_critic_agent · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`

## Production rules

- [ ] `N-01` — pre-production, before shot list · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-02` — choosing between two cut points or takes · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `N-03` — first 5 s · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-04` — every showcased mechanic · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-05` — music/beat edit · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `N-06` — right before the biggest peak · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `N-07` — beat sequencing · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-08` — shot-length edit · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-09` — spoiler control · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-10` — audio-visual sync · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `N-11` — flashing/pulsing content · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-12` — on-screen text · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-13` — fight or solo sequence in a MOBA highlight · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `N-14` — health bars on screen · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `N-15` — theme or stage that belongs to a hero · gate_owner: `planner` · proof: `<proof_uri>`
- [ ] `S-01` — surface can come within 0.5 m of lens · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-02` — any Base Color map · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-03` — Metallic map · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-04` — dielectric specular · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-05` — authoring roughness · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-06` — UV setup · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-07` — modular/tileable surfaces · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-08` — Nanite use · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-09` — normal/aux maps · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-10` — material sign-off · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-11` — decals/layers on close-up surfaces · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `S-12` — foliage and translucency · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-01` — every set-piece location · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-02` — landmark read test · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-03` — blockout before art dress · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-04` — modular kit · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-05` — scale check · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-06` — biome transitions · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-07` — lighting composition per set · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-08` — top-down / bird's-eye readiness · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-09` — World Partition + HLOD · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-10` — combat readability vs beauty · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `E-11` — landmark hierarchy · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-01` — any PCG output used in a shot · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-02` — hierarchical generation · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-03` — generation radii · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-04` — coarse-to-fine cascade · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-05` — before scatter · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-06` — exclusion zones · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-07` — anti-repetition at the shot's highest altitude · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-08` — scatter density by camera distance · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-09` — collision policy · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-10` — runtime vs baked · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-11` — HWRT instance budget · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-12` — Nanite/PVE foliage and landscapes · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `P-13` — cell boundaries · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `C-01` — lens choice per shot · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-02` — gameplay vs cinematic camera · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-03` — composition · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-04` — camera move per shot · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-05` — speed x lens · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-06` — shutter / motion blur · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-07` — depth of field · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-08` — exposure · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-09` — color/grade continuity · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-10` — post stack · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-11` — final render · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-12` — camera shake · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-13` — hit-stop · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-14` — screen direction / 180-degree rule · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-15` — top-down camera · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `C-16` — fades/flashes · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `XD-01` — set-piece to shot map · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-02` — architecture to camera · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-03` — combat to camera · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-04` — depth layers to transition · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-05` — top-down to traversal · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-06` — materials to close-up · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-07` — PCG density to camera altitude · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-08` — lighting beat · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-09` — sound to cut · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `XD-10` — occlusion to speed · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `OC-01` — any first-person shot · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-02` — any third-person shot · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-03` — every frame of a shot · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-04` — foreground occlusion budget · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-05` — near-clip safety · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-06` — before lighting polish and before final render · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-07` — interiors and doorways · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-08` — scripted FP cinematic · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-09` — gameplay to cinematic blend · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `OC-10` — invisible walls and blockers · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-01` — every cut · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-02` — match cut · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-03` — foreground wipe · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-04` — speed ramp · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-05` — camera-to-world handoff · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-06` — motion match · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-07` — graphic match · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-08` — audio-led cut · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-09` — whip-pan transition · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-10` — camera/transform curves · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-11` — anticipation to action to settle · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-12` — settle · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-13` — shake and hit-stop around cuts · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-14` — screen-side continuity · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-15` — beat sync tolerance · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-16` — graph editor tangents · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-17` — focal length change within a shot · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-18` — bake and reduce · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `TR-19` — transitions and hit effects in post · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-20` — shake, slide, drift or parallax · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-21` — slow motion made in post · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `TR-22` — choosing a post move for a camera angle · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `AN-01` — Locomotion có dịch chuyển · gate_owner: `character_animation_agent` · proof: `<proof_uri>`
- [ ] `AN-02` — Combat blend, contact và IK · gate_owner: `character_animation_agent` · proof: `<proof_uri>`
- [ ] `AN-03` — Aim offset, ADS và recoil · gate_owner: `character_animation_agent` · proof: `<proof_uri>`
- [ ] `AN-04` — Weapon socket và anti-clip · gate_owner: `character_animation_agent` · proof: `<proof_uri>`
- [ ] `AN-05` — Rig, retarget, facial và cloth trong khung · gate_owner: `character_animation_agent` · proof: `<proof_uri>`
- [ ] `CD-01` — Khóa ACES/OCIO và LUT trước grade · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CD-02` — SDR master và social SDR · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CD-03` — HDR delivery được bật · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CD-04` — Cutdown 9:16 được bật · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `HW-01` — MRQ temporal và spatial samples · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `HW-02` — MRQ warm-up frames · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `HW-03` — Frame-time budget trên máy đích · gate_owner: `env_agent` · proof: `<proof_uri>`

## Environment-to-Montage Readiness

- [ ] `EMR-01` — close-up sweep 0.3–0.5 m over hero surfaces · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-02` — texel density board at shot distance · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-03` — landmark silhouette ortho front/side/top · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-04` — occlusion sweep · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-05` — top-down scan at 3 altitudes · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-06` — lighting pop test with 3–6 m/s pans/orbits · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-07` — instance and perf check · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-08` — streaming continuity · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-09` — lighting/mobility hygiene · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-10` — determinism · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-11` — collision/visibility debug · gate_owner: `env_agent` · proof: `<proof_uri>`
- [ ] `EMR-12` — near-camera VFX · gate_owner: `env_agent` · proof: `<proof_uri>`

## Occlusion auto checks

- [ ] `AC-OCC-01` — spline_sweep · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `AC-OCC-02` — sightline_capsule · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `AC-OCC-03` — frame_occlusion_pct · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `AC-OCC-04` — screen_coverage · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`
- [ ] `AC-OCC-05` — near_clip · gate_owner: `camera_layout_agent` · proof: `<proof_uri>`

## Conflict decisions

- [ ] `CF-01` — hand-authored hero art vs PCG fill · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-02` — library/scanned assets vs custom sculpts · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-03` — no-cut oner vs fast montage cutting · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-04` — realism vs readability · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-05` — HWRT quality vs 60 fps · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-06` — dynamic Lumen vs baked/stationary lighting · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-07` — Nanite density vs overdraw/foliage · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-08` — FPS vs TPS for combat showcase · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-09` — cinematic blur/DOF/grain vs clarity · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-10` — speed ramp/hit-stop vs continuity · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-11` — telephoto vs wide lens · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-12` — runtime PCG vs baked determinism · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-13` — real-time capture vs MRQ render · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
- [ ] `CF-14` — photogrammetry/scans vs procedural materials · gate_owner: `editor_critic_agent` · proof: `<proof_uri>`
