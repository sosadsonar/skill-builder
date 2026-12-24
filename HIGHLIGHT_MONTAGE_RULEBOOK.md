# HIGHLIGHT MONTAGE PRODUCTION RULEBOOK
### Cinematic + Gameplay Hybrid · Unreal Engine 5 · Action/Shooter

| Field | Value |
|---|---|
| Document ID | `HM-RULEBOOK-1.4` |
| Date | 2026-12-25 |
| Profile tham chiếu (`rulebook.json → profile`) | Engine **UE 5.6+** (Lumen HWRT, Nanite, PCG, First Person Rendering Beta) · Genre **Action/Shooter hybrid** (melee + gunplay) · Runtime **90 s** (allowed 60–120 s) · 16:9 · 4K60 final via Movie Render Queue, 1080p60 social cutdown |
| Companion artifact | `rulebook.json` (schema 1.0.0) — machine-readable policy for Planner / Env Agent / Camera-Layout Agent / Character Animation Agent / Editor-Critic Agent |
| Scope | 5 layers: Narrative & Montage Direction · Core 3D & Surface Craft · Macro Environment & Worldbuilding · Procedural & Scattering · Cinematography, Camera & Post |

Với phiên dùng Blender, Unity, Godot hoặc chỉ duyệt file, chọn các mục phù hợp theo [phạm vi phiên](README.md#chọn-phạm-vi-theo-phiên). Ghi tiêu chí riêng của engine và thông số hiệu lực trong manifest dự án. Checklist rút gọn xác nhận riêng các ID đã chọn.

## Tag legend (bắt buộc đọc trước)

| Tag | Meaning |
|---|---|
| `[V]` | **VERIFIED-SOURCE** — claim lấy trực tiếp từ nguồn có tên (URL trong Part 1). Không thêm số liệu ngoài nguồn. |
| `[V-concept]` | Ý tưởng/quy trình được nguồn xác nhận, nhưng **ngưỡng số** trong rule là do tôi đặt → đọc kèm `[H]`. |
| `[H]` | **SYNTHESIZED-HEURISTIC** — quy tắc suy luận/tổng hợp từ nhiều nguồn, chưa được nguồn nào phát biểu nguyên văn. Phải kiểm chứng bằng playblast/test. |
| `[U]` | **UNVERIFIED-ACCESS** — nguồn tồn tại nhưng chưa đọc được toàn văn trong session này (paywall / 403 / chỉ có metadata). Ghi rõ từ khóa mở lại. **Critic loại `[U]` khỏi tập bằng chứng số.** |

---

# PART 1 — SOURCE REGISTRY & AUTHORITY NOTES

## 1.1 Pass 1 — Source Discovery Matrix

| ID | Layer | Author / Org | Format · Year | Core Takeaway (chỉ ghi điều đã xác minh) | Access / URL | Giới hạn & mức tin cậy |
|---|---|---|---|---|---|---|
| S01 | L1, L5 | Walter Murch | Book, *In the Blink of an Eye*, 2nd ed., Silman-James Press · 2001 | Rule of Six: Emotion 51% · Story 23% · Rhythm 10% · Eye-trace 7% · 2D plane of screen 5% · 3D space 4% | Sách; trọng số được xác nhận qua nhiều trích dẫn thứ cấp (studiobinder, filmproductiongenius, blogs.ischool.berkeley.edu) | Kinh điển ngành dựng phim; trọng số là heuristic ưu tiên, không phải định luật thực nghiệm |
| S02 | L1, L5 | Dori Arazi (Santa Monica Studio) | GDC 2019 | [Creating a Deeper Emotional Connection: The Cinematography of God of War](https://gdcvault.com/play/1025986/Creating-a-Deeper-Emotional-Connection) | [Bài viết riêng của Arazi, 2018](https://blog.playstation.com/2018/09/28/the-art-of-the-scene-cinematic-challenges-in-god-of-war/) | Tóm tắt GDC xác nhận chủ đề máy quay liền mạch. Bài viết mô tả chuyển điểm nhìn theo đà nhân vật. Toàn bài nói còn `[U]`. |
| S03 | L1, L5 | PlayStation × SMS: Dori Arazi, Phil Wilkins, Erol Oksuz | Podcast có transcript · 2020 | "Worlds Collide Ep. 2: The No-Cut Camera": blend giữa nửa tá camera tại một thời điểm; interstitial camera; "time puppeteer"; giữ ảo giác điều khiển khi chuyển gameplay→cinematic; over-shoulder tạo blind spot ~100°; camera rất sát Kratos | youtube.com/watch?v=kVmRHcOdsWs | Transcript auto (ASR) → trích dẫn có thể sai chính tả; ý chính đáng tin |
| S04 | L1, L5 | David Lam (Naughty Dog) | MIGS 2013 talk, ghi chú bởi GameAnim · 2013 | TLoU: camera "participatory" (ở sát, ngang tầm nhân vật); lens + depth để tạo mood; previz nhiều trước khi quay; "grounded realism" | gameanim.com/2014/01/20/last-us-cinematic-journey/ | Ghi chú thứ cấp, không phải transcript chính thức |
| S05 | L1, L5 | Anthony Newman (Naughty Dog) | GDC 2017 talk, đưa tin bởi Polygon + Medium · 2017 | Camera combat TLoU: systemic melee camera ghép attacker+defender vào cùng frame; animated camera cho finisher/grapple; cut camera (close-up) cho death; combat được choreograph để lộ mặt nhân vật; mục tiêu "readable" | polygon.com/2014/3/20/5530014/... · medium.com/... | Đưa tin gián tiếp → coi là "reported claim" |
| S06 | L1 | Matthew Boehm (Blizzard) | GDC 2017 | [Animation Bootcamp: The First Person Animation of Overwatch](https://www.gdcvault.com/play/1024319/Animation-Bootcamp-The-First-Person) | [Mô tả reel của Boehm](https://vimeo.com/170404730) · [Tường thuật Inven Global](https://www.invenglobal.com/articles/1187/how-overwatchs-first-person-animation-breathed-life-into-heroes) | GDC xác nhận chủ đề diễn tả cá tính trong góc nhìn thứ nhất. Chi tiết kiểm tầm nhìn lúc nạp đạn đến từ tường thuật. Toàn bài nói còn `[U]`. |
| S07 | L5 | Simon Unger (Robotoki) | GDC 2014 · slide | [Animation Bootcamp: Animating Cameras for Games](https://media.gdcvault.com/GDC2014/Presentations/Unger_Simon_Animation_Bootcamp_Animating.pdf) | Trang 14 và 37 | `[V-concept]` Đã đọc phần chữ về quang học và bố cục. Các ngưỡng FOV của C-02 và cách đặt chủ thể của C-03 là `[H]`. |
| S08 | L1, L5 | Jan Willem Nijman (Vlambeer) | Talk, INDIGO Classes · 2013 | "The Art of Screenshake" — 30 tricks: hitstop, camera kick, muzzle flash, bigger bullets, feedback density | youtube.com/watch?v=AJdEqssNZ-U | Slides/list mô tả xác minh; không có ngưỡng frame chính thức |
| S09 | L5 | Squirrel Eiserloh (SMU Guildhall) | GDC 2016 · slide | [Math for Game Programmers: Juicing Your Cameras With Math](https://media.gdcvault.com/gdc2016/Presentations/Eiserloh_Squirrel_JuicingYourCameras.pdf) | Trang 11–13 | `[V-concept]` Trauma giảm tuyến tính, đáp ứng theo bình phương hoặc lập phương. Chọn mức rung và giới hạn sau khi thử shot. |
| S10 | L1 | W3C | Standard, WCAG 2.3.1 "Three Flashes or Below Threshold" | Trang web đáp ứng tiêu chí nếu có tối đa 3 flash trong mọi cửa sổ một giây hoặc dưới cả ngưỡng flash chung và flash đỏ | [WCAG 2.1 SC 2.3.1](https://www.w3.org/TR/WCAG21/#three-flashes-or-below-threshold) | Đã đối chiếu tiêu chí. N-11 là quy ước duyệt montage của dự án |
| S11 | L1, L5 | Steve Swink | Book, *Game Feel* · 2008 | Cảm giác điều khiển thời gian thực: response, polish, camera như một phần của game feel | Sách | Kinh điển; không fetch |
| S12 | L1, L5 | Ollie Johnston & Frank Thomas (*The Illusion of Life*, 1981); Richard Williams (*The Animator's Survival Kit*, 2001) | Books | 12 nguyên lý animation: anticipation, breakdown, overshoot, follow-through, ease in/out… | Sách | Kinh điển |
| S13 | L5 | Epic Games | Unreal Fest 2024 talk · 2024 | "The Future of Gameplay Cinematic Authoring in Unreal Engine": procedural cameras/framing tích hợp Sequencer track | youtu.be/f6-KXQKYrYE | Transcript snippet xác minh; tính khả dụng phụ thuộc version engine |
| S14 | L2 | Wes McDermott (Adobe Substance 3D / Allegorithmic), ed. Cyrille Damez, Nicolas Wirrmann | *The PBR Guide* Part 1–2, 3rd ed. · 2018 | F0 dielectric = 0.04; base color tối không dưới 30 sRGB (tolerant) / 50 (strict), sáng không quá 240 sRGB; raw metal: metallic 235–255 sRGB, base color 180–255 sRGB; rust/paint = dielectric; texel density ảnh hưởng trực tiếp edge artifact | adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2 · PDF trên learndownload.adobe.com | Đọc trực tiếp; nguồn chuẩn cho Look-dev |
| S15 | L2 | Epic Games | Docs · UE 4–5.9 | Lightmap UV: không overlap, padding tối thiểu 4 texel, Lightmap Coordinate Index, Min Lightmap Resolution; UV0 = texture UV, UV1 = lightmap | dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine · .../generating-lightmap-uvs-in-unreal-engine · .../using-uv-channels-with-static-meshes-in-unreal-engine | Đọc trực tiếp |
| S16 | L2 | Epic Games | Docs · UE 5.x | Nanite: rigid mesh, hỗ trợ dynamic translation/rotation/non-uniform scale; fallback mesh khi không hỗ trợ; runtime displacement tessellation; performance phải đo theo content+hardware | dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine · .../working-with-naniteenabled-content · .../nanite-technical-details | Đọc trực tiếp |
| S17 | L2 | Morten Olsen (Insomniac Games) | GDC 2015 · slide | [The Ultimate Trim: Texturing Techniques of Sunset Overdrive](https://media.gdcvault.com/gdc2015/presentations/Olsen_Morten_TheUltimateTrim.pdf) | Trang 8 và 23–25 | `[V-concept]` Chuẩn hóa bố cục UV để thay vật liệu mà vẫn khớp cạnh. Kết hợp trim với vật liệu tileable. |
| S18 | L2, L3 | 80.lv artists (Barcelona modular env; Desert modular kit; Gothic procedural env…) | Breakdown articles · 2023–2026 | Workflow thực chiến: modular kit + tileable materials + trim sheets + Substance 3D Designer + UE5 | 80.lv/articles/creating-a-stylized-barcelona-environment-using-a-modular-architecture-kit · .../building-a-desert-scene-with-modular-kit-trim-sheets · .../making-of-a-modular-gothic-environment-with-procedural-systems-trim-sheets-custom-shaders | Nguồn cộng đồng có tên tác giả: tốt cho workflow, không phải số liệu kiểm soát |
| S19 | L3, L5 | Epic Games | "Lighting in Unreal Engine 5" (educators PDF) | Lumen + VSM + Nanite là dịch chuyển thế hệ về chiếu sáng; tiếp cận từ góc nhìn nghệ thuật | cdn2.unrealengine.com/lighting-for-educators-and-students...pdf | Tồn tại xác minh; chưa đọc toàn văn |
| S20 | L3 | Sarah Bonser (Hybrid Architects) | GDC 2018 talk | "World Building with Architecture" — kiến trúc như ngôn ngữ xây dựng thế giới | youtube.com/watch?v=V1n7Qmtp97g | Metadata xác minh |
| S21 | L3 | Tor Frick (Neon Giant) | GDC 2022 talk | "Building the World of The Ascent" | youtube.com/watch?v=FodXp5BkENk | Metadata xác minh |
| S22 | L3 | Joel Burgess & Nate Purkeypile | GDC 2016 talk + slides | "Modular Level Design" (Fallout 4): kit như ngôn ngữ, tái sử dụng, blockout → kit → dress | media.gdcvault.com/gdc2016/Presentations/Burgess_Joel_Modular%20Level%20Design.pdf | Slides xác minh |
| S23 | L3 | Epic Games | Docs · UE 5.x | World Partition: runtime hash set, streaming cell, cell size/loading range; HLOD sinh offline và được hoán đổi lúc runtime khi cell load/unload | dev.epicgames.com/documentation/unreal-engine/world-partition-in-unreal-engine · .../world-partition-hierarchical-level-of-detail-in-unreal-engine | Đọc trực tiếp |
| S24 | L3 | Aasim Zubair (Striking Distance Studios) | GDC session | "Building a Next-Gen World with a Small Environment Team" | schedule.gdconf.com/session/building-a-next-gen-world-with-a-small-environment-team/893304 | Metadata xác minh; năm chưa xác nhận |
| S25 | L4 | Epic Games | Docs · UE 5.x | PCG Framework: xây tool/content procedural từ asset utility tới cả thế giới; demo GDC 2023 | dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview | Đọc trực tiếp |
| S26 | L4 | Epic Games | Docs · UE 5.9 | 4 generation modes (non-partitioned, partitioned, hierarchical, runtime); Grid Size node đặt trước sampler; dữ liệu chỉ chảy grid lớn → grid nhỏ; Unbounded grid; duplicate khi cascade phải Cull Points Outside Actor Bounds; ưu tiên radius lớn hơn ở grid thô hơn; runtime sources: editor viewport, player, World Partition streaming source, PCG Generation Source Component | dev.epicgames.com/documentation/unreal-engine/using-pcg-generation-modes-in-unreal-engine | Đọc trực tiếp — nguồn kỹ thuật mạnh nhất cho Layer 4 |
| S27 | L4 | Epic Games | Docs · UE 5.9 | Point data: Transform, Bounds, Color, Density 0–1, Steepness, Seed (world-position consistent); Composite data cho set ops; Resource data cho mesh | dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-framework-data-types-reference | Đọc trực tiếp |
| S28 | L4 | Epic Games | Docs · UE 5.9 | Node reference (Loop/Subgraph recursion), PCG Development Guides, PCG Biome Core (experimental) | dev.epicgames.com/documentation/unreal-engine/pcg-development-guides · .../procedural-content-generation-framework-node-reference-in-unreal-engine | Đọc trực tiếp |
| S29 | L4 | SideFX | Houdini docs · current | Heightfield masks từ ảnh, noise, đặc trưng địa hình (slope, height, curvature), scripting; scatter có mask layer; projection với Total Point Count; xóa point theo mask | sidefx.com/docs/houdini/heightfields/scattersop.html · .../masking.html · .../projection.html | Đọc trực tiếp |
| S30 | L2, L4, L5 | Epic Games | Docs · UE 5.9 | Lumen targets 30/60 fps console: **8 ms / 4 ms** frame budget tại 1080p cho GI+reflection+fog; HWRT trên console khuyến nghị **< 100,000 instances** sau culling trong Ray Tracing Scene; pixel roughness **< 0.4** trace reflection ray; foliage roughness threshold; probe budget quá thấp → **lighting pops khi camera di chuyển nhanh**; moving static actor làm invalidate static cache; tắt Lumen Reflections tiết kiệm ~1 ms trên Series S | dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine | Đọc toàn trang — nguồn số liệu chính cho performance gate |
| S31 | L5 | Epic Games | Docs + API · 4.27–5.7 | SpringArm: `bDoCollisionTest` + `ProbeChannel` + `ProbeSize` để ngăn camera clip vào level; camera tự lùi/tiến khi bị che | dev.epicgames.com/documentation/unreal-engine/using-spring-arm-components-in-unreal-engine · .../API/Runtime/Engine/USpringArmComponent | Đọc trực tiếp |
| S32 | L5 | Nick Pruehs (Daedalic Entertainment) | Unreal Engine Tech Blog · 2018-04-27 | [Six Ingredients for a Dynamic Third Person Camera](https://www.unrealengine.com/tech-blog/six-ingredients-for-a-dynamic-third-person-camera) | Mục Camera Spring Arm | `[V-concept]` Bài viết mô tả component tùy biến trên UE4 tổng hợp thay đổi độ dài spring arm từ nhiều modifier mỗi frame. Kiểm riêng collision trên rig UE5. |
| S33 | L5 | Epic Games | Docs + 5.6 Release Notes · 2025 | First Person Rendering: render FP geometry tách khỏi world, FOV riêng, chống clipping tay/súng vào vật thể, self-shadow đầy đủ; 5.6 chuyển Beta | dev.epicgames.com/documentation/unreal-engine/first-person-rendering · .../unreal-engine-5-6-release-notes | Đọc trực tiếp |
| S34 | L5 | Epic Games | Docs · current | Movie Render Queue: render cinematic chất lượng cao, temporal sampling, ray tracing, nhiều định dạng output | dev.epicgames.com/documentation/unreal-engine/rendering-high-quality-frames-with-movie-render-queue-in-unreal-engine | Đọc trực tiếp |
| S35 | L5 | SIGGRAPH "Advances in Real-Time Rendering in Games" course | Course page · 2024–2025 | Diễn đàn học thuật cho kỹ thuật render real-time thế hệ Lumen/Nanite | advances.realtimerendering.com | Metadata xác minh; talk cụ thể chưa đọc `[U]` |
| S36 | L2, L3 | Epic Games | Docs · UE 5.4 | Using Nanite with Landscapes: Nanite trên Landscape cải thiện hiệu năng, đặc biệt với streaming/ray tracing | dev.epicgames.com/documentation/unreal-engine/using-nanite-with-landscapes-in-unreal-engine | Đọc trực tiếp |

## 1.2 Authority notes

- **Primary nhất (dùng làm căn cứ số liệu):** Epic docs (S15, S16, S23, S25–S28, S30, S31, S33, S34, S36), Substance PBR Guide (S14), SideFX docs (S29), W3C (S10).
- **Phạm vi xác minh ngày 2026-12-24.** S07, S09 và S17 có slide gốc. S32 đã đọc toàn bài sau lần truy cập 403 trước đây. Bốn nguồn này hỗ trợ các khái niệm ghi ở bảng 1.1. Các ngưỡng triển khai vẫn cần proof của dự án.
- **Báo chí/ghi chú thứ cấp:** S03 (transcript auto), S04 (notes), S05 (coverage). Coi là "reported claim".
- **Giới hạn bằng chứng.** S08, S13, S18–S22 và S24 chỉ cung cấp bối cảnh hoặc workflow trong registry này. Critic loại các nguồn có `numeric_evidence_allowed = false` và đối chiếu từng claim với nội dung đã đọc trước khi ghi nhận bằng chứng số.
- **Nguyên tắc vàng:** chỉ gắn `[V]` cho số có nguồn xác nhận trực tiếp. Phần suy ra hoặc áp dụng riêng cho dự án cần gắn `[H]` và kiểm chứng qua playblast/QA.

## 1.3 Access gaps — từ khóa mở lại (không tự điền)

| Nguồn | Trạng thái | Từ khóa / cách mở lại |
|---|---|---|
| S02 Dori Arazi · GDC 2019 | `[U]` phần trình bày đầy đủ | [Video GDC](https://www.youtube.com/watch?v=z0-ddTqz0XE) · cần đối chiếu transcript hoặc timecode của từng claim. |
| S06 Matthew Boehm · GDC 2017 | `[U]` phần trình bày đầy đủ | [Video GDC](https://www.youtube.com/watch?v=7t0hLZd_8Z4) · cần đối chiếu các ví dụ pose và reload với lời diễn giả. |
| S35 SIGGRAPH Advances 2024/2025 | `[U]` (talk cụ thể) | advances.realtimerendering.com/s2025 · "Lumen" / "Nanite" talk PDFs |
| Unreal Fest 2024 procedural camera talk | chỉ transcript snippet | "The Future of Gameplay Cinematic Authoring in Unreal Engine" Unreal Fest 2024 |

---

# PART 2 — MASTER RULEBOOK (ACTIONABLE SOP)

Cách đọc bảng: **Condition / Trigger** = khi nào áp dụng · **Actionable Standard** = làm gì để đạt · **Failure Mode** = anti-pattern · **Tag** = `[V]` nguồn trực tiếp, `[V-concept]`, `[H]` tổng hợp.

## 2.1 Layer 1 — Narrative & Montage Direction

| ID | Condition / Trigger | Actionable Standard | Failure Mode / Anti-Pattern | Tag & Source |
|---|---|---|---|---|
| N-01 | Pre-production, trước khi có shot list | Khoá **8-beat sheet** theo runtime mục tiêu: (1) 0–4 s Cold-open hook · (2) 4–12 s World + hero intro · (3) 12–35 s Escalation A · (4) 35–45 s Breath/scale · (5) 45–70 s Escalation B + antagonist · (6) 70–82 s Peak/signature · (7) 82–90 s Payoff/button · (8) title. Mỗi beat ghi: 1 từ cảm xúc, 1 promise, 2–4 shot slot, 1 audio cue. | Shot list ghép từ clip "trông ngầu" không có cột beat/cảm xúc ("bag of b-roll") | `[H]` cấu trúc trailer; rhythm theo S01 |
| N-02 | Chọn giữa 2 cut point / 2 take | Chấm theo Murch: **Emotion 51 → Story 23 → Rhythm 10 → Eye-trace 7 → 2D plane 5 → 3D space 4**. Nếu 3D continuity xung đột với emotion → giữ emotion. | Giữ screen-direction/continuity bằng mọi giá và làm rụng mất khoảnh khắc cảm xúc | `[V]` S01 |
| N-03 | 5 giây đầu | Shot đầu tiên phải chứa **core verb/fantasy** (vũ khí, ability, traversal) hoặc một "question image"; không logo, không fade-in chậm; cut đầu tiên ≤ 3.5 s. | Mở bằng logo, black fade, establishing shot chung chung | `[H]` |
| N-04 | Mỗi mechanic được showcase | Đặt 3 lần: **Tease** (một phần, bị che) → **Proof** (đầy đủ, đọc được, ≥ 2 s) → **Mastery** (kết hợp mechanic khác). | Mechanic chỉ xuất hiện 1 lần dưới dạng flash cut 0.3 s người xem không đọc được | `[H]` |
| N-05 | Nhịp cắt theo nhạc | Cut rơi trên downbeat/transient; peak hành động rơi trên accent; cho phép 1–2 cut syncopated lệch beat mỗi 20 s. | Cut nào cũng đúng metronome (máy móc) hoặc trôi 3+ frame khỏi accent | `[H]` — S01 rhythm |
| N-06 | Ngay trước peak lớn nhất | **0.3–0.8 s** audio drop/held breath rồi mới full mix + visual peak. | Toàn bộ video ồn ào từ 0:00 → peak không còn cảm giác peak | `[H]` |
| N-07 | Xếp thứ tự beat | Gán intensity 1–5 cho từng beat; không 2 beat liên tiếp cùng intensity; một peak toàn cục duy nhất ở **82–92%** runtime; button cuối ngắn và thấp hơn peak. | Hai peak liền nhau; peak ở 50% rồi 40 s plateau | `[H]` — S01 |
| N-08 | Edit shot length | Combat block ASL **1.8–3.0 s**; không quá **3 shot liên tiếp < 1.0 s**; mỗi insert < 1.2 s phải theo sau một anchor shot ≥ 2.5 s. | 10 s toàn flash 0.4 s → mỏi mắt, không đọc được gì | `[H]` |
| N-09 | Kiểm soát spoiler | Cho xem mechanic, ability, enemy, biome; không lộ final boss bị hạ, vị trí kết thúc, narrative resolution. | Trailer lộ frame ending hoặc toàn bộ upgrade tree | `[H]` |
| N-10 | Audio-visual sync | Mỗi hành động mạnh trên hình có SFX khớp trong **±3 frame**; mỗi SFX mạnh có nguyên nhân nhìn thấy trong ±3 frame. | Montage chỉ có nhạc, cú đấm không có tiếng, tiếng nổ không khớp hình | `[H]` |
| N-11 | Nội dung nhấp nháy | Đếm cả flash cục bộ và flash đỏ trong mọi cửa sổ trượt một giây, kể cả qua cut và khi hình đang freeze. Giới hạn dự án là **3 flash**. Xuất bản no-flash khi có yêu cầu. | Strobe impact flash, chuỗi frame trắng liên tiếp | `[H]` quy ước dự án dựa trên S10 |
| N-12 | Text on-screen | ≤ 1 text element mỗi 8 s; hiển thị ≥ 0.8 s; không che mặt/vũ khí focal; không đấu với cut cùng lúc. | Text trên mọi shot hoặc flash 0.3 s | `[H]` |
| N-13 | Đoạn giao tranh hoặc solo trong highlight MOBA | Năm nhịp: **báo hiệu → giới thiệu hai bên → đấu → đỉnh → dư âm**. Cận cảnh nằm ở các nhịp quanh trận đấu; lúc trao đòn giữ góc trên cao hoặc 3/4 cao để đọc được ai đánh ai. Vào giao tranh qua một chiêu hoặc vật tiền cảnh. | Cận cảnh ngay lúc trao đòn; trận nào cũng cùng một thứ tự | `[H]` — video Frieren LoL do người dùng đưa |
| N-14 | Thanh máu trên hình | **Mặc định tắt.** Khi cần thì là lớp trong suốt riêng, có mốc bắt đầu và kết thúc, dùng được ở mọi góc máy; máu và vị trí lấy từ trận, không vẽ áng chừng. Hiện/ẩn dần **4–8 frame**. Nhuộm theo cảnh nhưng vẫn phân biệt được phe. | Nướng thanh máu vào hình; để suốt phim; nhuộm đến mức không rõ phe | `[H]` |
| N-15 | Theme/sân khấu của một tướng | Có diễn tiến: bắt đầu từ đâu, lan thế nào, cái gì giải nó (tướng chết, mạng hạ cuối hoặc hết phim). So **3 hướng** bằng ảnh tĩnh trước khi render. Solo có hướng riêng. | Theme bật tắt theo cut không lý do; một prompt dùng cho cả phim lẫn solo | `[H]` |

## 2.2 Layer 2 — Core 3D & Surface Craft

| ID | Condition / Trigger | Actionable Standard | Failure Mode / Anti-Pattern | Tag & Source |
|---|---|---|---|---|
| S-01 | Surface có thể cách lens ≤ 0.5 m trong bất kỳ shot nào | Nâng lên **close-up class**: sculpt riêng + normal/micro detail riêng; texel density **≥ 1024 px/m** trên mặt nhìn chính (mid **≥ 512 px/m**); pass Close-up Sweep (EMR-01). | Close-up hero mờ texel, bề mặt phẳng trong khi background lại quá chi tiết | `[H]` ngưỡng; tầm quan trọng texel density `[V]` S14 |
| S-02 | Mọi Base Color map | Dielectric: tối nhất **30 sRGB** (tolerant) / **50 sRGB** (strict); sáng nhất **≤ 240 sRGB**; không nhét sáng/đổ bóng vào Base Color, chỉ cho phép micro-occlusion. | Sơn đen tuyệt đối, trắng tuyệt đối, ánh sáng/AO nướng sẵn trong Base Color | `[V]` S14 |
| S-03 | Metallic map | Raw metal: metallic **235–255 sRGB** và Base Color **180–255 sRGB**; rust/paint/dirt xử lý như dielectric (đen) với grey chuyển tiếp ở lớp mỏng. | Metal = trắng nhưng albedo tối; gỉ sét vẫn để metal | `[V]` S14 |
| S-04 | Specular của dielectric | Dùng **F0 = 0.04** linear mặc định; chỉ override qua specular level range 0–0.08 (map 0–1). | Tự bịa F0, "shiny hack" cho mọi bề mặt | `[V]` S14 |
| S-05 | Author roughness | Roughness suy ra từ normal detail + logic hao mòn; không để hằng số trên hero surface; phải thấy highlight của key light bị phá vỡ ở framing cuối. | Roughness phẳng → nhựa/xà phòng; roughness mâu thuẫn normal | `[V-concept]` S14; ngưỡng `[H]` |
| S-06 | UV setup | UV0 = material UV, texel density đều trên mặt nhìn chính, seam đặt ở mặt sau/cạnh khuất; nếu dùng lightmap: UV1 không overlap, padding **≥ 4 texel**, set Lightmap Coordinate Index, resolution ≥ Min Lightmap Resolution. | Panel kề nhau lệch texel density; lightmap UV chồng nhau; rò sáng ở seam | `[V]` S15 |
| S-07 | Bề mặt modular/tileable | Dùng chung trim sheet + tileable material cho kit; texture unique chỉ dành cho hero prop/landmark; kiểm tra density liên tục tại chỗ trim gặp unique asset. | Mỗi mảng tường một bộ 4K riêng → tốn memory, nhiễu thị giác | `[V-concept]` S17, S18 · phân lớp hero `[H]` |
| S-08 | Dùng Nanite | Nanite cho hero mesh rigid, chi tiết cao (hỗ trợ dynamic translation/rotation/non-uniform scale); phải có fallback mesh; tránh displacement/WPO runtime trên bề mặt trong bán kính 2 m quanh camera nếu chưa đo. | Đòi Nanite deform/skeleton; không có fallback → mất geometry trên đường không hỗ trợ | `[V-concept]` S16; bán kính `[H]` |
| S-09 | Normal/aux maps | Normal chỉ mang form bề mặt, không chứa bóng đổ lớn/ánh sáng có hướng; AO là map riêng; detail normal stack không được "bơi" ở góc xiên. | Nướng ánh sáng vào normal → sai khi đèn đổi | `[V-concept]` S14 |
| S-10 | Material sign-off | Duyệt mọi hero material dưới ánh sáng Lumen cuối cùng, cạnh gray reference + color chart; loại material chỉ đẹp trong material editor/một rig đèn. | Material tinh chỉnh cô lập → cháy sáng hoặc bết bẩn trong scene | `[H]` |
| S-11 | Decal/layer trên close-up | Bake/flatten micro-layer trước render cuối; ≤ 3 decal layer hiển thị trên một hero close-up; kiểm tra góc xiên + max anisotropy. | 10 lớp grunge chồng → shimmer, aliasing, bết | `[H]` |
| S-12 | Foliage & translucency | Nếu reflection không đọc được trên foliage trong shot: đặt foliage reflection roughness threshold = 0 (`r.Lumen.Reflections.MaxRoughnessToTraceForFoliage 0`); tránh overdraw translucent dày trong shot top-down. | Reflection ray từng pixel trên cỏ = đốt ms; card translucent chồng lớp | `[V]` S30 |

## 2.3 Layer 3 — Macro Environment & Worldbuilding

| ID | Condition / Trigger | Actionable Standard | Failure Mode / Anti-Pattern | Tag & Source |
|---|---|---|---|---|
| E-01 | Mỗi set-piece location | Một landmark trội cho mỗi vista (một "image"); silhouette của nó đọc được từ hero camera path mà không cần UI. | Vista là mớ hình ngang hàng nhau, không có "postcard" đáng nhớ | `[H]` — ngôn ngữ kiến trúc S20/S21 |
| E-02 | Landmark read test | Landmark đọc được ở 3 khoảng cách (≈10 m, 40–60 m, 150–250 m) + ortho silhouette từ trên xuống; trượt ở bất kỳ mức nào → đổi kích thước hoặc vị trí. | Landmark chỉ có chi tiết, biến mất ở xa/top-down | `[H]` |
| E-03 | Blockout trước khi dress | Blockout camera spline/corridor trước, clearance radius **≥ 0.75 m (TP)** / **≥ 1.0 m (FP)**, max step/grade; không prop nào nằm trong corridor. | Dress set xong mới phát hiện camera đâm tường | `[H]` — cơ chế occlusion S31/S33 |
| E-04 | Modular kit | Ghi tài liệu grid/pivot convention; piece tuân thủ; mọi seam lộ ra phải có cover (pillar, trim, rubble, foliage); chỉ xoay quanh trục dự định. | Kit lệch pivot; mảnh nổi/chồng thấy rõ ở close-up | `[V-concept]` S22; `[H]` |
| E-05 | Scale check | Đặt human-scale proxy tại mỗi camera landing; playblast đầu tiên duyệt cùng nhân vật trong frame trước khi dress cuối. | Phát hiện megalophobia/toy-scale sau khi đã lighting | `[H]` — S20 |
| E-06 | Chuyển biome | Mỗi biên biome có lý do địa hình/khí hậu/hạ tầng (độ cao, ẩm, bóng râm, phế tích); không đổi biome trong một camera move liên tục. | Sa mạc → tuyết qua một quả đồi, không có dải chuyển tiếp | `[H]` — logic mask S29 |
| E-07 | Lighting composition mỗi set | 3 lớp: ambient/sky, key cho landmark, accent; vùng focal sáng nhất/bão hoà nhất; nhắm **≥ 3:1** tương phản luminance giữa focal và surround. | Sáng đều phẳng; focal tối hơn background | `[H]` — S19 |
| E-08 | Top-down / bird's-eye readiness | Mái nhà/mặt đất/bóng đổ tạo thành hình khối graphic; density + tiling đúng ở 40–120 m; lớp khí quyển nằm dưới camera; HLOD swap không bao giờ lộ. | Mái nhà trống, prop trùng lặp thành lưới, sương pop ở 60 m | `[H]` — S23/S25 |
| E-09 | World Partition + HLOD | Định nghĩa cell size + HLOD loading range theo vùng; rebuild HLOD sau khi dress xong; bay toàn bộ montage camera path ở standalone, kiểm tra cell/HLOD pop. | HLOD build trên geometry cũ; pop giữa dolly; mất landmark xa | `[V]` S23; ngưỡng `[H]` |
| E-10 | Readability vs beauty của arena | Arena có lane vào/ra/cover đọc được từ gameplay camera; dress đẹp không bao giờ che enemy hoặc silhouette người chơi trong combat lane. | Set đẹp nhưng combat thành nhiễu thị giác | `[H]` — S05 |
| E-11 | Phân cấp landmark | 1 primary + 2–3 secondary landmark mỗi vista; không landmark thứ hai có contrast/saturation ngang bằng ở cùng vùng màn hình. | Hai focal point đánh nhau, chia sự chú ý | `[H]` |

## 2.4 Layer 4 — Procedural & Scattering (PCG)

| ID | Condition / Trigger | Actionable Standard | Failure Mode / Anti-Pattern | Tag & Source |
|---|---|---|---|---|
| P-01 | Mọi PCG output dùng trong shot | Khoá seed theo component/cell; output giống hệt giữa editor, PIE và MRQ; chạy lại 3 lần xác nhận deterministic; seed world-position consistent. | Re-roll scatter giữa các take → "flicker"/lỗi continuity | `[V-concept]` S27; test `[H]` |
| P-02 | Hierarchical generation | Grid Size node đặt **trước** sampler; mesh lớn ở grid thô, mesh nhỏ ở grid mịn; dữ liệu chỉ chảy **thô → mịn**; nhiều input khác grid → output theo grid nhỏ nhất; graph nặng một lần dùng Unbounded. | Đòi dữ liệu mịn điều khiển grid thô; generate trùng | `[V]` S26 |
| P-03 | Generation radii | Tăng Generation Radius theo kích thước cell từ grid mịn đến grid thô. Kiểm tra override trên component và chỉnh Cleanup Radius Multiplier. | Grid mịn có bán kính sinh lớn hơn grid thô | `[V]` S26 |
| P-04 | Cascade thô → mịn | Chèn **Cull Points Outside Actor Bounds** ở chỗ point thô nhân bản sang cell mịn. | Instance trùng + hiệu năng sụp | `[V]` S26 |
| P-05 | Mask trước khi scatter | Density suy từ slope/height/curvature/distance-to-path/water + noise; không scatter trên mật độ đồng nhất thô. | Rắc đều khắp nơi ("procedural confetti") | `[V]` S29, S27 |
| P-06 | Exclusion zones | Loại cứng: camera corridor (E-03), footprint landmark + 2 m, combat lane, spawn point, top-down sightline; density = 0 mask, dùng difference/intersection. | Bụi cây mọc xuyên camera; cỏ che combat lane | `[H]` |
| P-07 | Anti-repetition (nhìn từ altitude cao nhất của shot) | ≥ 3 biến thể mesh mỗi scatter class, rotation jitter, scale **0.85–1.15**, density nhiễu 2 tần số; kiểm tra từ camera cao nhất; prune tay chỗ lặp lộ liễu. | Cây/đá clone thành lưới thấy được → "PCG tell" | `[H]` |
| P-08 | Density theo khoảng cách camera | Full density chỉ trong ~10 m quanh camera path; 10–30 m giảm/merge; > 30 m card/HLOD/none; cull distance theo class. | Cỏ dày như nhau ở 100 m → đốt ms cho chi tiết vô hình | `[H]` |
| P-09 | Collision policy | Cỏ/foliage: không collision; scatter tương tác gameplay: simple collision; loại khỏi combat lane trừ khi cố ý. | Complex collision trên 50k bụi cỏ | `[H]` |
| P-10 | Runtime vs baked | Runtime generation chỉ cho thứ người chơi sẽ lại gần; hero shot của montage dùng output baked/partitioned khoá seed hoặc cell prewarm. | Hitch/pop lúc quay hero shot; mỗi take một kiểu | `[H]` — cơ chế S26 |
| P-11 | HWRT instance budget | Giữ Ray Tracing Scene **< 100,000 instances** sau culling trên console target; cull radius/angle, `VisibleInRayTracing` off cho skybox/kitbash chồng lớp/foliage dày; xác minh bằng `Stat SceneRendering`. | 300k instance đá chồng nhau → Lumen HWRT sụp | `[V]` S30 |
| P-12 | Foliage/landscape Nanite | Dùng Nanite landscape (5.4+) và vegetation Nanite-ready (PVE) cho vista lớn; kiểm tra overdraw/translucency ở top-down. | Card masked bật Nanite chồng lớp → overdraw | `[V]` S36, S28 |
| P-13 | Biên cell | Test mọi partition boundary mà camera đi qua: không seam (double instance, hốc trống, bước nhảy density); overlap/cull ở mép. | Một đường thẳng lộ liễu trên scatter khi nhìn từ trên xuống | `[H]` |

## 2.5 Layer 5 — Cinematography, Camera & Post

| ID | Condition / Trigger | Actionable Standard | Failure Mode / Anti-Pattern | Tag & Source |
|---|---|---|---|---|
| C-01 | Chọn lens cho shot | Theo **Lens by Intent** (bảng 2.7): 14–24 mm cho tốc độ/scale/immersion; 28–50 mm trung tính/hero; 70–135 mm nén không gian/cảm xúc/chi tiết. HFOV = 2·atan(18/f) với filmback 36 mm. | Lens ngẫu nhiên; tele thể thao trên hành động ngang nhanh | `[H]` — toán dẫn xuất |
| C-02 | Gameplay cam vs cinematic cam | Gameplay: **90–110° FP / 60–75° TP**. Shot cinematic: CineCamera riêng với filmback/lens; không "zoom gameplay cam" rồi gọi là cinematic; nếu cần thấy tay/súng ở FP, bật First Person Rendering. | FOV 50 gameplay ngột ngạt; cinematic = gameplay cam + zoom | `[H]` — S33, S07 |
| C-03 | Composition | Focal point ở giao điểm 1/3 (hoặc giữa khung nếu muốn áp đảo); eye-line ở 1/3 trên; chừa look-room theo hướng nhìn/chuyển động; horizon thẳng trừ khi tilt có chủ đích. | Nhân vật giữa khung nhìn ra ngoài khung; horizon nghiêng ngẫu nhiên | `[H]` — S07 |
| C-04 | Camera move mỗi shot | Một move trội duy nhất (push, pull, orbit, pan, crane, static). Move kép chỉ trong "oner" liên tục có beat riêng. | Push + orbit + zoom + roll trong 1.5 s | `[H]` |
| C-05 | Tốc độ × lens | Move nhanh dùng wide/close cam; move chậm chiêm nghiệm mới dùng tele; whip-pan kết thúc ở wide/normal, không bao giờ trên macro tele. | Whip 135 mm → smear chóng mặt | `[H]` |
| C-06 | Shutter / motion blur | Tương đương shutter 180°: 1/48–1/50 s ở 24 fps, 1/120 s ở 60 fps (motion blur 0.5); frame impact hero có thể giảm blur để cú đánh đọc được. | Blur 360° nhòe combat; zero blur trên move nhanh → judder | `[H]` |
| C-07 | Depth of field | Close-up: DOF mỏng tách chủ thể (≈ f/1.8–2.8); establishing/scale: deep focus (≈ f/5.6–8); không xếp chồng DOF nặng + motion blur nặng + grain trên shot gameplay nhanh. | Mọi thứ mờ; hoặc close-up deep focus nền rối | `[H]` |
| C-08 | Exposure | Khoá manual exposure theo shot hoặc adaptation chậm; không auto-exposure pump khi push/cut. | Độ sáng trôi giữa shot; mỗi cut một exposure | `[H]` |
| C-09 | Color/grade continuity | Trong một beat giữ white balance + grade nhất quán; accent màu chỉ dành cho focal element/readability cue; kiểm tra still từng shot. | Shot trước teal sau cam; accent màu đẻo vào background | `[H]` |
| C-10 | Post stack | Thứ tự: DOF → motion blur → bloom → exposure/tonemap → grade → grain/vignette; grain nhẹ; review ở 1080p ~8 Mbps để bắt "compression mud". | Grain nặng + CA + vignette trên footage 1080p nhanh | `[H]` |
| C-11 | Final render | Render bằng **Movie Render Queue**: temporal/spatial sampling và warm-up frames theo HW-01…HW-03 để Lumen/reflection hội tụ, seed cố định; soi các frame camera tăng tốc mạnh tìm Lumen pop; có thì render lại. | Screen capture real-time với TSR ghosting và Lumen pop | `[V-concept]` S34, S30; sampling `[H]` |
| C-12 | Camera shake | Mô hình trauma: cộng trauma **0.15–0.4** mỗi cú; biên độ = trauma²; decay tuyến tính **1–2/s**; clamp ≤ **1.5°** rotation, ≤ **3 cm** translation; trauma = 0 ở mọi cut. | Rung liên tục; rung mang qua cut; rung ở shot thoại/beauty | `[V-concept]` S09 · mức rung và reset `[H]` |
| C-13 | Hit-stop | **2–5 frame** @60 fps cho melee impact; **1–3 frame** cho gunshot/cú nhỏ; freeze animation nhưng camera micro-motion vẫn chạy; không bao giờ hit-stop trong camera move kể chuyện. | Freeze 10 frame (cảm giác lag); hit-stop đúng frame cut | `[H]` — S08 |
| C-14 | Screen direction / 180° rule | Trong một beat giữ subject ở một phía màn hình + hướng chuyển động; chỉ đảo ở biên beat hoặc qua neutral cutaway. | Hero nhảy trái↔phải mỗi cut (mất phương hướng) | `[H]` — film grammar, S01 |
| C-15 | Top-down camera | Altitude **40–120 m**, **35–50 mm**, chỉ descend/orbit chậm; không whip; lớp mây/haze dưới camera; xác nhận HLOD/PCG ở độ cao đó. | Whip/tilt ở 100 m; LOD/HLOD pop đột ngột | `[H]` |
| C-16 | Fade/flash | Hard cut to black **≤ 4 frame** hoặc dip-to-white cho memory flash; không dissolve dài trong action block; dissolve chỉ ở act break. | Cross-dissolve 1 s giữa các cú đấm (giết nhịp) | `[H]` |

## 2.6 Cross-Domain Synthesis — Set-piece ↔ Shot ↔ Beat (Montage-Specific)

Đây là phần **Pass 3**: nối kỹ thuật môi trường (L2–L4) với nhịp dựng phim (L1, L5).

| ID | Liên kết | Quy tắc hợp nhất | Failure Mode | Tag |
|---|---|---|---|---|
| XD-01 | Set-piece ↔ Shot map | Mỗi set-piece có "shot map": beat nào, camera nào, vùng PCG nào lọt vào khung. Không set-piece nào chỉ có 1 loại shot — tối thiểu 2 (vd. TPS đọc combat + top-down khoe layout/scale). | Set-piece đẹp nhưng trailer chỉ dùng 1 góc | `[H]` |
| XD-02 | Architecture ↔ Camera | Landmark của set phải xuất hiện ở: 1 establishing/rear-follow, 1 gameplay shot (làm nền), 1 close-up detail (chứng minh craft). | Landmark chỉ có trong concept art, không có trong shot nào | `[H]` |
| XD-03 | Combat ↔ Camera | Chọn camera theo mechanic phải đọc: melee combo → TPS over-shoulder; shooting → FPS hoặc TPS; finisher → close-up cut + animated camera (tiền lệ TLoU). | Dùng top-down cho melee combo cần thấy đòn | `[H]` — S05, S06 |
| XD-04 | Depth layers ↔ Transition | Set có 3 lớp: foreground (silhouette wipe) · midground (action) · background (landmark). Dùng vật thể foreground lướt qua lens làm match-cut wipe tự nhiên. | Mọi thứ cùng khoảng cách → không có cut nào che được | `[H]` |
| XD-05 | Top-down ↔ Traversal | Top-down hé lộ route/path → cut sang rear-follow đi đúng path đó, cùng motion vector ("plan then execute"). | Top-down rồi cắt sang path khác hoàn toàn | `[H]` |
| XD-06 | Materials ↔ Close-up | Dồn texel density/unique sculpt cho 3–5 hero prop được close-up; không tiêu vào background. | Background nét như poster, hero close-up mờ | `[H]` — S14 |
| XD-07 | PCG density ↔ Camera altitude | Density/HLOD/variant rule khác nhau theo camera thấp/cao nhất của beat; khoá budget scatter theo beat trước khi render. | Sửa PCG cho shot top-down làm hỏng shot ngang | `[H]` |
| XD-08 | Lighting beat | Mỗi beat chỉ 1 sự kiện sáng (sét, nổ, tia sáng) đồng bộ accent nhạc; không xếp 2 sự kiện sáng trong 1 beat. | Nổ + sét + muzzle flash cùng frame → trắng xoá | `[H]` |
| XD-09 | Sound ↔ Cut | Accent cuối của beat A rơi vào frame đầu của beat B (J-cut/L-cut cho phép) để cut có chủ đích. | Cắt xong mới có tiếng, hoặc tiếng kết thúc trước cut | `[H]` |
| XD-10 | Occlusion ↔ Speed | Camera càng nhanh → clearance radius càng lớn + lens càng wide; shot chậm mới cho phép corridor hẹp + tele. | Whip camera trong hành lang 1.2 m | `[H]` — §2.8 |

## 2.7 Camera Grammar & Shot Selection Matrix

### Bảng quyết định (bắt buộc)

| Shot type | Narrative job (khi nào chọn) | Action speed | Arch complexity | Duration điển hình | Lens / HFOV (36 mm filmback) | Motion grammar | Occlusion guard | Chọn sai → hậu quả |
|---|---|---|---|---|---|---|---|---|
| **FPS (First-Person)** | Immersion, "bạn là vũ khí"; khoe weapon feel, reload, ADS, ability tức thời | Cao | Thấp–TB (không cần đọc toàn thân) | 1.5–4.0 s | Gameplay 90–110°; cinematic FP có thể 70–90° | Handheld micro-jitter, weapon sway, head-bob có kiểm soát | First Person Rendering (FOV riêng, anti-clip); near clip 5–10 cm; cấm geometry trong bán kính 0.35 m quanh rig | Không thấy nhân vật → mất bản sắc; va chạm tay/súng vào tường |
| **TPS over-the-shoulder** | Đọc combat, nhận diện nhân vật, spatial awareness | TB–Cao | TB | 2.0–6.0 s | 60–75° (≈ 23,5–31,2 mm tương đương) | Follow + shoulder offset, spring-arm lag | SpringArm `bDoCollisionTest`, ProbeSize 12–20 cm, min arm ≥ 1.2 m; cấm tường trong 30–50 cm phía sau | Nhân vật bị tường che / camera xuyên tường |
| **Close-up** | Cảm xúc, chứng minh craft bề mặt, impact tức thời | Thấp, hoặc đóng băng bằng speed ramp | Không quan trọng (bokeh) | 0.8–2.5 s | 50–135 mm (15.2–39.6°) | Static/push chậm; DOF mỏng | Sightline từ lens tới mắt/miệng không bị che; không hạt bụi/lens dirt che mặt; near clip nhỏ | Mờ texel, lộ seam, mặt bị particle che |
| **Front Hero** | Giới thiệu nhân vật, uy lực/phong cách antagonist | Thấp | TB (landmark phía sau làm scale) | 2.0–5.0 s | 35–50 mm (39.6–54.4°), low angle | Slow push-in hoặc orbit nhẹ | Kiểm tra tangent giữa silhouette và kiến trúc; không cột mọc từ đầu | Nhân vật "dính" vào background, thiếu uy |
| **Rear / Follow (chase)** | Momentum, "chạy về phía landmark", world reveal | Cao | Cao (hành lang đọc được) | 2.0–6.0 s | 28–40 mm (48.5–65.5°) | Stabilised chase, leading lines | Quét clearance suốt path; vật che ngẫu nhiên ≤ 10% theo OC-04, tiền cảnh có chủ đích ≤ 30% cho góc máy này | Đâm tường, mất landmark, mỏi mắt |
| **Top-down / God-view (bird's-eye)** | Hệ thống, scale, layout set-piece, mật độ PCG, chiến thuật | Thấp–TB | Cao (layout mái/sân/bóng) | 2.0–8.0 s | 35–50 mm (39.6–54.4°) từ altitude 40–120 m | Descend/orbit chậm | HLOD/distance LOD/PCG density check; cấm tháp cao foreground; mây dưới camera | Thấy lưới lặp PCG, HLOD pop, mái trống |
| **Orbit / Arc** | Khoe shape language hero asset, kiến trúc | Thấp | TB–Cao | 1.5–4.0 s | 24–35 mm (54.4–73.7°) | Arc đều quanh tâm, 1 chiều | Pre-compute cung quét, không vướng tường/cột ở mọi frame | Cung orbit cắt qua tường |
| **Whip / Speed-ramp insert** (dùng như transition) | Nối 2 beat, tạo năng lượng | Rất cao | Thấp | 0.3–0.8 s | 18–28 mm (65.5–90.0°) | 2–4 frame smear, vào/ra cùng hướng | Chỉ dùng ở không gian mở; không dùng trong top-down | Nhòe không đọc được, chóng mặt |

### Decision order (chạy đúng thứ tự, 4 câu hỏi)

1. **Cảm xúc/ý niệm chính là gì?** → nếu là nhân vật/cảm xúc: Close-up / Front Hero; nếu là "tôi đang ở trong đó": FPS; nếu là "tôi đang kiểm soát cuộc chiến": TPS.
2. **Điều gì bắt buộc phải đọc được?** (mechanic / khuôn mặt / layout / landmark) → mechanic = TPS/FPS; layout+scale = Top-down/Rear-Follow; craft = Close-up.
3. **Tốc độ hành động & lần "breath" gần nhất?** → nhanh + vừa có 3 shot ngắn = cần shot ≥ 2.5 s (Rear/Establishing); chậm = cho phép Close-up/Orbit.
4. **Rủi ro occlusion & scale của môi trường?** → hành lang hẹp: TPS/FP; không gian mở: Rear/Orbit/Top-down; nhiều vật cản: tránh whip, tăng clearance.

**Khi 2 lựa chọn xung đột:** áp dụng Murch (N-02): Emotion > Story > Rhythm > Eye-trace > 2D > 3D. Không bao giờ hy sinh Emotion/readability để giữ 3D continuity.

### Lens / FOV conversion (filmback 36 mm, 16:9 → HFOV = 2·atan(18/f))

| Focal (mm) | 14 | 18 | 24 | 28 | 35 | 50 | 70 | 85 | 100 | 135 |
|---|---|---|---|---|---|---|---|---|---|---|
| HFOV (°) | 104.3 | 90.0 | 73.7 | 65.5 | 54.4 | 39.6 | 28.8 | 23.9 | 20.4 | 15.2 |
| Dùng cho | Whip/immersion cực đại | FPS rộng, establishing | Rear-follow, orbit, scale | Rear-follow, TPS | Front hero, TPS xa | Neutral/hero | Nén nhẹ, cận cảnh | Close-up cảm xúc | Cận chi tiết | Nhấn chi tiết cực đại |

> Bảng FOV là toán suy ra từ công thức, không phải số liệu đo từ nguồn nào (`[H]`). Các ngưỡng mm-thuộc-về-cảm-xúc là heuristic.

## 2.8 Occlusion & Sightline Integrity — FP/TP không bao giờ bị che

> Yêu cầu bắt buộc của brief: **góc nhìn thứ nhất không bị vật cản/môi trường che; góc nhìn thứ ba cũng vậy.** Các rule dưới đây là điều kiện blocking trước render.

| ID | Condition / Trigger | Actionable Standard | Failure Mode | Tag & Source |
|---|---|---|---|---|
| OC-01 | Mọi shot First-Person | Dùng **First Person Rendering** (UE 5.6 Beta) cho tay/súng: FOV riêng, chống clipping vào vật thể trong world, self-shadow đầy đủ. Rig camera có hình trụ trống bán kính **0.35 m** dọc path; tia tới trước 10 m không trúng geometry. | Tay/súng xuyên tường; đầu camera lọt vào prop | `[V-concept]` S33; số `[H]` |
| OC-02 | Mọi shot Third-Person | SpringArm: `bDoCollisionTest = true`, `ProbeChannel` riêng (loại trừ pawn, gồm world static/dynamic), `ProbeSize` **12–20 cm** (≥ bán kính near-clip), min arm **≥ 1.2 m** trừ khi cố ý shoulder-close; bật camera lag để hồi vị mượt. | Camera xuyên tường; giật khi probe thoát tường; cánh tay co lại quá sát | `[V-concept]` S31, S32 · số `[H]` |
| OC-03 | Mỗi frame của shot | **Sightline check** camera → focal point (đầu/ngực/vũ khí): capsule 20–30 cm không bị chặn; silhouette focal bị che **≤ 15%**. | Cột/đồng đội/pillar che mặt hero đúng lúc | `[H]` |
| OC-04 | Foreground occlusion budget | Vật cản vô tình: **≤ 10%** frame và không bao giờ che đầu hoặc tay cầm vũ khí. Foreground framing cố ý (silhouette): ≤ 40% frame, ≤ 25% thời lượng shot. | Che 40% khung vì "điện ảnh" nhưng mất hành động | `[H]` |
| OC-05 | Near-clip safety | Near clip **5–10 cm** (FP) hoặc đặt theo CineCamera; không bề mặt hero/particle sprite nào nằm trong near-clip ở bất kỳ frame nào; sprite gần camera phải fade theo Near Camera Fade. | Sprite nổ "cắt đôi" ở mép màn hình; mặt hero bị xén | `[H]`; Near Camera Fade `[V]` |
| OC-06 | Trước lighting polish + trước final render | Chạy **swept-sphere/capsule (0.3–0.5 m)** dọc camera spline trong Sequencer; fail nếu có bất kỳ hit nào. Tự động hoá bằng script/Blueprint test. | "Để mắt kiểm tra" → lọt 1 frame đâm tường | `[H]` |
| OC-07 | Nội thất & cửa | Cửa/arch phải rộng **≥ 1.6 m (TP)** / **≥ 1.2 m (FP)** hoặc cắt trước; vùng spring-arm co phải trống; shot over-shoulder sát tường phải test clearance phía sau. | TPS kẹt cửa; camera bật ra ngoài trời | `[H]` |
| OC-08 | FP cinematic scripted | Giữ camera ở eye height, sightline tới target; không đặt geometry trong **0.6 m** phía trước trừ khi đó là tương tác cố ý. | FP "cinematic" lùi vào thùng container | `[H]` |
| OC-09 | Blend gameplay → cinematic | Không hard cut từ gameplay camera đang di chuyển khi input còn giữ; dùng interstitial/blend camera (**0.25–0.5 s**) hoặc giữ ảo giác điều khiển; test **cả frame blend**, không chỉ 2 đầu. | Frame giữa blend camera nằm trong tường | `[V-concept]` S03; số `[H]` |
| OC-10 | Invisible wall / blocker | Blocker vô hình không được chặn camera probe: tách collision channel cho camera, hoặc dùng blocking volume riêng; hiển thị debug probe channel khi duyệt. | Camera "đâm" vô hình vào không khí rồi giật | `[H]` |

## 2.9 Transition, Animation & Keyframe Spec

### 2.9.1 Cut / Transition rules

| ID | Condition / Trigger | Actionable Standard | Failure Mode | Tag & Source |
|---|---|---|---|---|
| TR-01 | Mọi cut | Cắt **on action** (giữa chuyển động) hoặc on beat; không cắt trên frame đã settle tĩnh, trừ khi là punctuation có chủ đích. | Cắt khi nhân vật đứng yên → cảm giác ngắt quãng | `[H]` — S01 rhythm |
| TR-02 | Match cut | Giữ screen position **±10%** khung hình, motion direction **±15°**, scale chủ thể tương đương; cắt trong **1–3 frame** quanh đỉnh chuyển động. | Nhân vật "nhảy" vị trí, đổi hướng đột ngột | `[H]` |
| TR-03 | Foreground wipe | Vật thể tối/foreground quét qua lens để giấu cut (dùng depth layers XD-04). | Wipe nửa vời: vật thể chỉ che 20% khung | `[H]` |
| TR-04 | Speed ramp | 100% → **25–40%** trong **80–150 ms**, giữ **150–350 ms** (impact), về 100% trong **120–250 ms**; tối đa **1–2 ramp / 30 s**; audio pitch tuỳ chọn. | Slow-mo liên tục → mất ý nghĩa; ramp quá gắt (giật) | `[H]` |
| TR-05 | Camera-to-world handoff (gameplay → cinematic) | Không hard cut khi player camera đang chạy + input đang giữ; dùng interstitial/blend camera **0.25–0.5 s** hoặc giữ ảo giác điều khiển (input còn sống); test cả frame blend (OC-09). | Cắt cái rụp → mất continuity cảm xúc | `[V-concept]` S03; số `[H]` |
| TR-06 | Motion match | Kết shot A và mở shot B cùng vector vận tốc camera (lệch ≤ ±20%), hoặc ngược hướng có chủ đích để "snap". | Camera đang push sang phải, shot sau pull sang trái vô tội vạ | `[H]` |
| TR-07 | Graphic match | Match hình khối trội / bố cục sáng (mặt trăng tròn → muzzle flash; hành lang → nòng súng). | Match chỉ giống màu, không giống shape | `[H]` |
| TR-08 | Audio-led cut | Cắt sớm/muộn **1–2 frame** quanh transient để tạo cảm giác J/L-cut; hit peak khớp trong **±2 frame**. | Cắt lệch 4–5 frame khỏi transient → cảm giác "trượt" | `[H]` |
| TR-09 | Whip-pan transition | Chỉ với **2–4 frame** smear; hướng exit = hướng entry; cấm whip trong top-down và trong hành lang hẹp. | Whip 180° không khớp hướng → rối | `[H]` |
| TR-14 | Screen-side continuity | Trong một beat giữ subject một phía + hướng nhìn; đảo phía chỉ ở biên beat hoặc qua neutral cutaway. | Hero lộn trái/phải liên tục | `[H]` — C-14 |
| TR-15 | Beat sync tolerance | Cut rơi đúng frame transient (offset 0) cho action hit; **±2 frame** cho music accent; lệch ≥ 3 frame = fail QA. | "Gần đúng" beat → cảm giác nghiệp dư | `[H]` |

### 2.9.2 Keyframe, curve & animation polish rules

| ID | Condition / Trigger | Actionable Standard | Failure Mode | Tag & Source |
|---|---|---|---|---|
| TR-10 | Curve camera/transform | Mặc định **S-curve (ease-in-out)**; đến đích ease-out (nhanh→chậm), rời đi ease-in; hold dùng soft ease **2–4 frame** (không dừng robot); cho phép "moving hold". | Linear cứng / Sudden stop; giật ở keyframe | `[H]` — S12 |
| TR-11 | Anticipation → action → settle | **2–4 frame** anticipation trước đòn ở 60 fps; 1 breakdown; overshoot **3–8%** biên độ move rồi settle; follow-through trên vải/vũ khí/tóc. | Đòn đánh bắt đầu tức thì không có anticipation → yếu | `[H]` — S12 |
| TR-12 | Settle | Damped settle **4–8 frame**; không dead stop; nếu lăn tăn → cắt ngắn shot thay vì kéo dài settle. | Rung lắc dư thừa; settle dài hơn cả cú đánh | `[H]` — S12 |
| TR-13 | Shake & hit-stop quanh cut | Reset trauma = 0 ở frame đầu shot mới; không hit-stop xuyên cut; VFX simulation time phải khớp time dilation của speed ramp. | Rung còn dư từ shot trước; hạt khói chạy sai tốc độ khi slow-mo | `[H]` — C-12/C-13 |
| TR-16 | Graph editor tangents | Camera rail/key: Bezier auto-clamped; không linear trừ track tốc độ đều cố ý; căn tangent để cung mượt (không S-wobble); không key noise lên transform — dùng CameraShakeBase cộng dồn. | Bật/tắt tangent lung tung → camera "sóng"; shake nướng vào curve không tắt được | `[H]` |
| TR-17 | Dolly-zoom | Nếu đổi focal length giữa shot, bù bằng dolly để giữ kích thước chủ thể, trừ khi muốn hiệu ứng vertigo có chủ đích. | Zoom đơn thuần = "video quay tay" | `[H]` |
| TR-18 | Bake & reduce | Sau polish, bake 1 key/frame nếu engine/tool cần; nếu không, giữ curve editable; focal/zoom key phải nằm cùng track thời gian với camera move. | Nướng sớm rồi không sửa được nhịp | `[H]` |
| TR-19 | Chuyển cảnh và hiệu ứng trúng đòn ở hậu kỳ | Sinh keyframe bằng [scripts/keyframes.py](scripts/keyframes.py): mốc do người dựng hoặc trận đấu cho, kèm phong cách và seed. Xem `keyframes/gif/<kỹ thuật>.gif` trước khi chọn. Giữ `marks.json`, `edit.json` và seed cùng bản dựng. | Một con số cho mọi cú đánh; đoán mốc từ beat; bản dựng không làm lại được | `[H]` — [keyframes/README.md](keyframes/README.md) |
| TR-20 | Rung, trượt, trôi máy, parallax | Không frame nào hở mép. Lấy phần dư từ chính hiệu ứng, ước lượng trước theo bảng đo. Tới khoảng **10%** thì phóng to hình; hơn nữa thì render rộng hơn hoặc dùng plate. | Một mức overscan cho mọi shot; góc đen khi rung | `[H]` — đo trên clip của một phim, xem [bảng](keyframes/README.md#phần-dư-quanh-khung) |
| TR-21 | Slow-motion làm ở hậu kỳ | fps nguồn ≥ fps giao / tốc độ chậm nhất (30 fps ở 0,3× cần **100 fps**). Chỉ render các giây đó ở fps cao, hoặc giữ đoạn chậm đủ ngắn. | Một hình đứng 3–4 frame rồi gọi là slow-mo | `[H]` |
| TR-22 | Chọn hiệu ứng hậu kỳ theo góc máy | Mỗi clip khai `view` (`top`, `side`, `close`, `eyes`), để `keyframes.py plan` tự chọn hoặc lấy một combo làm cho góc đó. Tra bằng `keyframes.py suits <góc> [<góc kế>]`. Đổi góc máy thì **cắt trơn**, trừ khi có chiêu phủ kín khung đúng chỗ cắt. Cận cảnh và góc nhìn thứ nhất không đổi tốc độ giữa cảnh; muốn chậm thì render chậm cả cảnh. | Smooth shake, trượt hay quất giữa top-down và ngang tầm; velocity trên chân dung; dùng `force` để tắt cảnh báo | `[H]` — bảng và số đo ở [keyframes/README.md](keyframes/README.md) |

### 2.9.3 Bảng tham số nhanh (đồng bộ với `rulebook.json → thresholds`)

| Tham số | Giá trị | Tag |
|---|---|---|
| Speed ramp slow | 25–40% · in 80–150 ms · hold 150–350 ms · out 120–250 ms · ≤ 1–2 / 30 s | `[H]` |
| Hit-stop @60 fps | melee 2–5 frame · gunshot 1–3 frame | `[H]` |
| Camera shake | trauma +0.15–0.4 · amp = trauma² · decay 1–2/s · ≤1.5° · ≤3 cm · reset at cut | `[V-concept]` S09 · tham số `[H]` |
| Match cut | screen pos ±10% · motion dir ±15° · cut 1–3 frame quanh peak motion | `[H]` |
| Beat sync | action 0 frame · music ±2 frame · fail ≥3 frame | `[H]` |
| Shutter | 180°: 1/48–1/50 @24 fps · 1/120 @60 fps | `[H]` |

### 2.9.4 Profile highlight MOBA

`rulebook.json → profile_overrides.moba_highlight` thay mặc định khi phiên chọn profile này. Các số là heuristic `[H]` rút từ một phim đã làm và một video tham khảo.

| Rule | Mặc định | MOBA | Lý do |
|---|---|---|---|
| C-15 | cao 40–120 m, 2–8 s | cao **17–36 m**, 2–12 s | Tướng cao khoảng 2 m, ở 40 m trở lên không đọc được đòn |
| TR-04 | ≤ 1–2 ramp / 30 s | ≤ **4** ramp / 30 s | Montage velocity đặt nhịp ở tốc độ |
| TR-09 | cấm whip trong top-down | cho phép whip **giữa hai shot** | Lệnh cấm nhắm vào máy quất ngay trong shot top-down |

## 2.10 Environment-to-Montage Readiness Checklist

Chạy **trước lighting polish** (blocking) và **trước final render** (regression). Mỗi mục cần kết quả QA và proof. Chỉ tiếp tục khi mọi mục blocking đã được duyệt.

| ID | Test | Pass criteria | Fail action | Blocking? | Tag |
|---|---|---|---|---|---|
| EMR-01 | **Close-up sweep** 0.3–0.5 m qua mọi hero surface | Không blur texel > 2 px; không lộ UV seam, z-fighting, decal swim; normal detail hiện rõ; decal không nhòe | Nâng asset lên close-up class (S-01) hoặc đổi shot | Có | `[H]` |
| EMR-02 | **Texel density board** ở khoảng cách shot | Hero ≥ 1024 px/m · mid ≥ 512 px/m; không lệch density đột ngột qua seam trim/unique | Sửa UV/scale texture hoặc hạ cấp shot | Có | `[H]` |
| EMR-03 | **Silhouette / landmark ortho** (front/side/top) | Landmark đọc ở 3 khoảng cách + top-down silhouette; 1 primary, ≤ 3 secondary | Resize/move landmark (E-02, E-11) | Có | `[H]` |
| EMR-04 | **Occlusion sweep** | Swept capsule dọc spline không hit; OC-01…OC-10 pass; spring-arm test; near clip test; foreground budget | Sửa path/prop; không "chữa" bằng crop | Có | `[H]` — S31, S33 |
| EMR-05 | **Top-down scan** | 3 altitude; không lưới lặp PCG; không HLOD pop; không seam cell; mái có chi tiết | Re-seed/scale variants/rebuild HLOD | Có | `[H]` |
| EMR-06 | **Lighting pop test** | Pan/orbit 3–6 m/s khắp set; không Lumen pump/pop; auto-exposure locked; radiance cache budget đủ | Tăng probe budget / khoá exposure / warm-up MRQ | Có | `[V-concept]` S30, tốc độ test `[H]` |
| EMR-07 | **Instance & perf check** | Với HWRT trên console, kiểm < 100k instance sau culling. Dùng profiling đích cho các nền tảng khác. Kiểm frame time theo budget đã duyệt và cấu hình foliage | Cull/exclude RT, giảm scatter class, software RT | Có | `[V]` S30 |
| EMR-08 | **Streaming continuity** | Bay/dolly toàn path ở standalone; không hitch, cell/HLOD pop, thiếu PCG | Prewarm cell / bake output / rebuild HLOD | Có | `[H]` — S23 |
| EMR-09 | **Lighting/mobility hygiene** | Static/Movable đúng; không static actor bị move (invalidate GDF); HLOD build sau dress cuối | Sửa mobility, rebuild HLOD | Có | `[V]` S30, S23 |
| EMR-10 | **Determinism** | Re-render 1 s slice: khớp pixel (trừ temporal noise); seed PCG khoá; cùng build | Khoá seed, tắt randomness runtime | Có | `[H]` |
| EMR-11 | **Collision/visibility debug** | Show collision + probe channel; không blocker vô hình trong corridor; invisible wall loại khỏi camera probe | Sửa channel/volume | Có | `[H]` — OC-10 |
| EMR-12 | **Near-camera VFX** | Sprite/particle fade trước near plane; không full-screen whiteout; flash ≤ 3/s | Sửa fade distance / giảm flash | Có | `[H]` — N-11 |

## 2.11 Character & Animation Pipeline

Các mục áp dụng theo nội dung trong khung và theo build đích. Character Animation Agent chuẩn bị proof, Camera/Layout kiểm các tình huống FP/TP và Critic duyệt kết quả trước khi tick.

| ID | Khi áp dụng | Quy định [H] | Lỗi cần phát hiện | Proof tối thiểu |
|---|---|---|---|---|
| AN-01 | Locomotion có dịch chuyển | Ghi chủ thể điều khiển displacement trong shot manifest. Dùng in-place khi gameplay/capsule hoặc Sequencer điều khiển quỹ đạo. Dùng root motion cho đòn/dịch chuyển do clip dẫn khi cần giữ điểm tiếp xúc. Với mỗi đoạn chỉ định một nguồn displacement và kiểm handoff world transform, hướng và vận tốc. | Root motion cộng thêm dịch chuyển capsule/track, chân trượt hoặc nhân vật bật vị trí khi handoff. | Playblast có overlay root/capsule và log transform qua handoff. |
| AN-02 | Combat blend, contact và IK | Duyệt pose vào, impact và recovery ở thời gian thật và sau retime. Căn phase giữa các clip; pin chân/tay khi có contact, blend trọng số IK khi vào/ra contact. Kiểm trên địa hình và góc máy thực của shot. | Blend làm mất hit pose, foot slide, IK snap hoặc tay xuyên mục tiêu. | Playblast có marker contact, IK và impact frame. |
| AN-03 | Aim offset, ADS và recoil | Khóa pose cơ sở của aim offset và miền pitch/yaw đã test. Kiểm chuyển hip-fire ↔ ADS, đổi vai nếu có, hướng nòng/reticle và thứ tự aim/recoil/IK ở FP/TP đang dùng. | Aim lệch reticle, pose xoắn ở biên, additive recoil bị áp hai lần. | Capture overlay reticle/nòng và test ở tâm, biên của miền aim. |
| AN-04 | Weapon socket và anti-clip | Ghi skeleton, socket, transform offset và tay đỡ cho từng vũ khí. Sweep các frame equip, reload, ADS và cận vật cản với FOV, near clip và đường máy của shot. Kiểm mesh, tay, nòng, VFX và giao cắt với môi trường. | Vũ khí bật socket, xuyên tay/thân/tường hoặc bị cắt ở near plane. | Playblast kèm socket axes và log sweep/near-clip tại frame rủi ro. |
| AN-05 | Rig, retarget, facial và cloth trong khung | Ghi revision skeleton/rig và retarget pose hoặc map nếu dùng mocap. Kiểm biến dạng skin ở pose cực trị. Kiểm facial sync với cue và cloth contact sau retime nếu thấy trong shot. | Chốt take khi còn lỗi skin, lệch facial cue hoặc cloth xuyên mesh. | Playblast cận và manifest rig/retarget của take. |

## 2.12 Color & Deliverable Profile

Dùng `profile.color_deliverable_profile`. Các giá trị `null` là slot chờ brief/config đã duyệt. SDR bật mặc định. Bật HDR hoặc 9:16 trong profile thì phải chốt reference hoặc safe-zone tương ứng trước khi duyệt bản giao.

| ID | Khi áp dụng | Quy định [H] | Lỗi cần phát hiện | Proof tối thiểu |
|---|---|---|---|---|
| CD-01 | Khóa ACES/OCIO và LUT trước grade | Khai báo pipeline màu, config ACES/OCIO và version nếu dùng, input transform theo nguồn, working space, display/view, output transform theo deliverable và phiên bản LUT/look nếu có. Ghi nơi áp từng transform từ capture/MRQ qua grade/export để tránh áp lại. | Đổi config giữa shot, LUT không có revision hoặc double tone-map. | Config/manifest đã duyệt và still đối chiếu gameplay với cinematic. |
| CD-02 | SDR master và social SDR | Khóa SDR reference theo brief đích, gồm primaries, transfer, range và reference display. Review trên display đã hiệu chuẩn theo reference và đối chiếu waveform, tag màu của file encode, shadow/highlight và continuity trong beat. | Grade hoặc export SDR khi chưa chốt reference hay tag encode sai. | Bản encode test, scope capture và báo cáo kiểm tag/display. |
| CD-03 | HDR delivery được bật | Khóa HDR reference theo brief đích, gồm primaries, transfer, range, reference display và target luminance đã duyệt. Nếu profile yêu cầu HDR10, kiểm metadata theo spec giao hàng. Duyệt HDR và SDR riêng theo reference tương ứng. | Dùng lại grade/transform SDR tùy tiện hoặc gán metadata chưa đo/duyệt. | Bản encode HDR test, kết quả kiểm metadata và báo cáo review trên HDR display. |
| CD-04 | Cutdown 9:16 được bật | Chốt overlay safe-zone đã duyệt theo nền tảng, phiên bản giao hàng và kích thước xuất. Reframe theo shot bằng camera/crop keyframe có chủ đích. Kiểm focal face/action, reticle, caption, logo và UI ở cả frame biên lẫn transition. Nếu mất thông tin, đổi framing/shot hoặc dời graphics rồi duyệt lại. | Center-crop toàn montage hoặc dùng safe-zone chung chưa có spec. | Review encode 9:16 có overlay và timecode, kèm nguồn spec safe-zone dự án. |

## 2.13 Hardware Calibration Slots

Dùng `profile.hardware_calibration_slots`. Temporal/spatial samples, engine/render warm-up frames và budget realtime/MRQ đều để `null` với trạng thái `[NEEDS_HW_BENCHMARK]`. Chỉ điền từ log đo và manifest trên hardware/build/preset đích. Giữ gate tương ứng ở `blocked` trong lúc thiếu benchmark.

| ID | Khi áp dụng | Quy định [H] | Lỗi cần phát hiện | Proof tối thiểu |
|---|---|---|---|---|
| HW-01 | MRQ temporal và spatial samples | Benchmark các cặp temporal/spatial trên build, hardware, độ phân giải và preset đích. Dùng đoạn nhanh/có nhiều motion và shot tĩnh đại diện, kiểm aliasing/ghosting và chi phí render, ghi cặp đã duyệt vào preset. | Chép sample count từ máy khác hoặc dùng mặc định làm benchmark proof. | MRQ preset, log thử và frame comparison. |
| HW-02 | MRQ warm-up frames | Đo warm-up engine/render theo preset trên cut hoặc shot đại diện có streaming, Lumen và VFX. So frame đầu được giữ với các frame đã ổn định để chốt số frame. Kiểm lại sau đổi build hoặc preset có ảnh hưởng. | Dùng số warm-up cố định khi chưa kiểm pop/hitch ở đầu shot. | Log warm-up và frame đầu đối chiếu mẫu đã hội tụ. |
| HW-03 | Frame-time budget trên máy đích | Chốt budget cho capture realtime và chi phí mỗi output frame MRQ theo yêu cầu dự án. Log theo từng shot trên hardware đích, ghi rõ metric thống kê, resolution, build, GPU/driver, preset và ngữ cảnh tải. Đối chiếu kết quả với budget tương ứng. | Dùng Lumen pass budget làm tổng frame-time hoặc suy frame-time từ FPS xuất file MRQ. | Profiling log và manifest hardware/preset có budget được duyệt. |

---

# PART 3 — CONFLICT & TRADE-OFF MATRIX

Nguyên tắc: **không xoá bỏ phe nào** — mỗi hàng là một quyết định có điều kiện. Cột "Chọn A khi / Chọn B khi" là điều kiện vận hành.

| ID | Tranh luận | Phe A | Phe B | Quyết định (điều kiện chọn) | Neo nguồn |
|---|---|---|---|---|---|
| CF-01 | Hero art thủ công vs PCG fill | Hand-authored set-piece (kiểm soát composition) | PCG scatter (mật độ, biến thiên, scale) | **Hybrid:** corridor camera + focal 20–30 m quanh path làm tay; bulk scatter bằng PCG; prune tay phần thấy trong shot top-down/wide. Không để PCG đặt bất cứ thứ gì trong camera corridor. | S25–S29 |
| CF-02 | Asset thư viện/scan vs custom | Custom sculpt/trim cho hero | Megascans/thư viện cho mid/background | Asset thư viện chỉ dùng ngoài bán kính close-up (≥ 2 m khỏi lens) hoặc phải remesh/retexture; nếu lọt close-up → hạ shot hoặc thay asset. | S14, S17, S18 |
| CF-03 | No-cut camera (GoW) vs montage cắt nhanh | Oner liên tục: immersion, continuity cảm xúc | Cắt nhanh: năng lượng, nén thời gian | Dùng **oner bên trong một beat**, cắt **giữa các beat**. Giữ tối đa 1 oner làm signature. Không trộn oner dài với nhịp cắt 0.5 s trong cùng beat. | S02, S03, S01 |
| CF-04 | Realism vs readability | Vật liệu/ánh sáng physically plausible | Silhouette, màu VFX, pose phóng đại để đọc | Realism cho **bề mặt/ánh sáng**; readability thắng cho **silhouette, màu ability, pose lúc combat nhanh**. Khi xung đột ở tốc độ cao → readability. | S14, S05, S08 |
| CF-05 | HWRT quality vs 60 fps / instance budget | HWRT: reflection/GI đẹp | Software RT / giảm instance: ổn định frame time | HWRT cho hero shot ít foliage (mốc console < 100k RT instance sau culling); software RT hoặc cull mạnh cho top-down/rừng dày; đo `Stat SceneRendering` trước khi chốt. | S30 |
| CF-06 | Dynamic Lumen vs baked/stationary | Lumen: thay đổi sáng, thời tiết, phá hủy | Baked/stationary: ổn định, rẻ | Lumen mặc định cho gameplay + sự kiện sáng động; cân nhắc baked/stationary cho set tĩnh xa, nội thất dày, hoặc shot cần ổn định tuyệt đối; không trộn 2 hệ trong cùng một beat mà không match grade. | S30, S15, S19 |
| CF-07 | Nanite density vs overdraw | Nanite: hình học cực dày, đơn giản hóa pipeline | Kiểm soát overdraw/foliage: card, LOD truyền thống | Nanite cho rigid rock/architecture/landscape; foliage masked/translucent giữ card/PVE, tránh stack trong top-down; đo GPU cost ở shot altitude cao nhất. | S16, S36, S30 |
| CF-08 | FPS vs TPS cho combat | FPS: immersion, weapon feel | TPS: đọc đòn, nhân dạng nhân vật, không gian | Chọn theo mechanic phải đọc (XD-03): shooting/ADS → FPS; melee combo/character skill → TPS; không đổi camera giữa một đòn liền mạch trừ khi có beat chuyển (aim/ability). | S05, S06, S33 |
| CF-09 | Cinematic blur/DOF vs clarity | Blur + DOF + grain: điện ảnh | Không blur: đọc nhanh, nén tốt | Close-up/chậm: cho phép DOF mỏng + grain nhẹ. Gameplay nhanh: giảm blur ở frame impact, giữ DOF nền nhẹ; luôn review ở 1080p ~8 Mbps. | S34, S30 (hội tụ), `[H]` |
| CF-10 | Speed ramp/hit-stop vs continuity | Impact: slow-mo, freeze | Liền mạch: tốc độ thật | Ramp chỉ 1–2 lần/30 s, hit-stop 1–5 frame, không áp lên camera move kể chuyện; nếu continuity của beat quan trọng hơn → bỏ hit-stop. | S08, S09, S12 |
| CF-11 | Tele vs wide lens | Tele: nén, cảm xúc, cô lập | Wide: tốc độ, scale, immersion | Wide cho traversal/FP/TPS/hành động nhanh; tele cho mặt, chi tiết, vista nén; không tele cho di chuyển ngang nhanh. | S07, `[H]` |
| CF-12 | Runtime PCG vs baked determinism | Runtime: thế giới sống, phản ứng player | Baked/locked: tái lập, không hitch | Montage dùng baked/partitioned khoá seed hoặc prewarm; runtime chỉ giữ cho phần gameplay thật sự tương tác trong shot; nếu phải runtime → prewarm cell + fixed seed + EMR-10. | S26, S27 |
| CF-13 | Real-time capture vs MRQ render | Capture gameplay thật: authentic | MRQ: chất lượng cao, temporal ổn định | Hero cinematic + cutscene: MRQ. Gameplay showcase: capture thật (hoặc MRQ với cùng grade) — không trộn 2 look khác nhau trong cùng beat; nếu trộn, match grade/exposure trước. | S34, S30 |
| CF-14 | Photogrammetry/scanned vs procedural material | Scan: chi tiết thật | Procedural: kiểm soát, tile được, rẻ | Scan cho hero surface cần chi tiết tự nhiên; procedural/Substance cho tile/modular + biến thể; scan khi vào close-up phải kiểm tra độ phân giải + lighting baked trong albedo. | S14, S18 |

---

# PART 4 — MACHINE-READABLE POLICY

File: **`rulebook.json`** (JSON Schema-like, schema_version `1.0.0`), parse bằng bất kỳ agent nào. Cấu trúc:

```
rulebook.json
├── schema_version / meta
├── profile              # engine, genre, duration, aspect, delivery, assumptions
├── thresholds           # ngưỡng dùng chung, tra thêm điều kiện trong từng rule
├── sources              # registry rút gọn: id, org, author, year, url, verification, verification_status
├── rules[]              # {id, layer, when, action, anti_pattern, tag, sources[]}
├── camera_grammar       # shots{}, decision_order[]
├── occlusion_policy     # FP/TP/sightline/foreground/near-clip rules + auto checks
├── transition_policy    # match cut, speed ramp, hitstop, shake, curves
├── environment_readiness# checklist {id, test, pass, fail_action, blocking}
├── conflicts[]          # {id, debate, choose_a_when, choose_b_when, default}
├── qa_gates             # Planner / Env / CameraLayout / CharacterAnimation / EditorCritic
├── checklist_policy     # ID các gate tổng hợp và điều kiện duyệt proof
└── audit               # pass 4 scores, open_gaps
```

### 4.1 Agent ↔ gate mapping

| Agent | Gate và phạm vi kiểm |
|---|---|
| **Planner** | `qa_gates.planner`, QA-PLANNER. Duyệt beat sheet, hook, mechanic proof, pacing và flash. |
| **Env Agent** | `qa_gates.env_agent`, QA-ENV. Duyệt surface, environment, PCG, toàn bộ EMR-01…EMR-12 và HW-03. |
| **Camera/Layout Agent** | `qa_gates.camera_layout_agent`, QA-CAMERA. Duyệt lens, framing, OC-01…OC-10 và AC-OCC-01…AC-OCC-05, transition, HW-01/HW-02 và CD-04 khi bật 9:16. |
| **Character Animation Agent** | `qa_gates.character_animation_agent`, QA-ANIMATION. Duyệt AN-01…AN-05 theo shot. |
| **Editor/Critic Agent** | `qa_gates.editor_critic_agent`, QA-CRITIC. Duyệt edit, grade, bản giao và evidence gate. Với claim số, loại mọi nguồn có `verification_status.numeric_evidence_allowed = false` rồi kiểm nguồn còn lại có xác nhận đúng claim. Giá trị heuristic cần proof đo/test trên build hoặc shot đích. |

Mục `must_pass` và `auto_fail` cụ thể nằm trong từng gate JSON. Checklist làm việc nằm trong `state/<montage>/<shot>.json` và bản Markdown tương ứng. Xem [quy trình Anti-Fake-Tick và reset](README.md#quy-trình-anti-fake-tick).

### 4.2 Cách agent tự kiểm tra (pseudo-flow)

```
1. Load rulebook.json → profile (nếu project override → merge rồi chạy lại gates)
2. Planner: sinh 8-beat → check qa_gates.planner → fail → sửa, không đi tiếp
3. Env Agent: blockout (E-03) → camera path corridors → PCG/kit
4. Camera/Layout: chọn shot theo camera_grammar.decision_order → áp occlusion_policy
   → swept capsule test (OC-06) → trả shot list kèm shot_id, lens, duration, clearance_ok
5. Character Animation: kiểm AN-01..05 trên take và camera thực tế
6. Env và Camera/Layout: EMR-01..12 trên path đã dựng trước lighting polish và kiểm lại trước final.
7. Camera/Layout và Editor/Critic: duyệt benchmark, cut list, grade và encode thử theo profile.
8. Ghi proof và kết quả Critic vào shot/montage state. Chỉ render final khi các blocking gate đã pass.
9. Đối chiếu bản xuất thực tế với cấu hình và reference đã duyệt trước khi giao.
```

### 4.3 Thresholds đã chuẩn hoá (xem đầy đủ trong `rulebook.json`)

`duration_s [60,120]` · `peak_window_pct [82,92]` · `asl_combat_s [1.8,3.0]` · `first_cut_by_s 3.5` · `audio_drop_s [0.3,0.8]` · `flash_max_per_s 3` · `texel_density_px_per_m {hero:1024, mid:512}` · `basecolor_srgb {dark_tolerant:30, dark_strict:50, bright_max:240}` · `metal_srgb {metallic_min:235, basecolor_min:180}` · `dielectric_f0 0.04` · `lightmap_padding_texels 4` · `hwrt_instance_cap 100000` · `lumen_reflection_roughness_threshold 0.4` · `camera_clearance_m {tp:0.75, fp:1.0}` · `springarm_probe_m [0.12,0.20]` · `springarm_min_arm_m 1.2` · `doorway_width_m {tp:1.6, fp:1.2}` · `speed_ramp {slow_pct:[25,40], in_ms:[80,150], hold_ms:[150,350], out_ms:[120,250]}` · `hitstop_frames_60fps {melee:[2,5], gun:[1,3]}` · `shake {trauma_add:[0.15,0.4], decay_per_s:[1,2], max_rot_deg:1.5, max_trans_cm:3}` · `match_cut {screen_pos_pct:10, motion_dir_deg:15, peak_motion_window_frames:3}` · `beat_sync_frames {action:0, music:2, fail_off_frames:3}`.

---

# APPENDIX A — PASS 4: SELF-AUDIT & GAP CLOSURE

## A.1 Điểm độ phủ & độ cụ thể (1–5)

Điểm dưới đây là bản tự đánh giá tại Pass 4, trước các phần bổ sung 2.11–2.13.

| Tầng | Source coverage | Rule specificity | QA-ability (đếm/kiểm được) | Điểm yếu |
|---|---|---|---|---|
| L1 Narrative & Montage | 4 | 4 | 4 | Chưa có transcript đầy đủ GDC 2019; ASL/beat windows là heuristic |
| L2 Core 3D & Surface | 4 | 5 | 5 | Thiếu quy trình animation nhân vật có xương (rig/skinning) — ngoài scope montage env |
| L3 Macro Env & Worldbuilding | 4 | 4 | 4 | Nguồn kiến trúc chủ yếu metadata; chưa đọc slide |
| L4 Procedural & Scattering | 5 | 5 | 5 | PCG Biome Core còn experimental — API có thể đổi |
| L5 Cinematography & Post | 5 | 4 | 4 | Số frame/ramp/shutter là heuristic; "Six Ingredients" 403; chưa có color grading LUT khoá cứng |
| **Tổng** | **4.4** | **4.4** | **4.4** | Đạt ngưỡng xuất bản; các heuristic phải được playblast xác nhận |

## A.2 Vòng truy vấn bổ sung đã chạy (Pass 4 gap closure)

- `Unreal Engine spring arm probe size collision →` xác nhận S31 (`bDoCollisionTest`, `ProbeChannel`, `ProbeSize`).
- `Unreal First Person Rendering docs →` xác nhận S33 (FOV riêng, anti-clip, self-shadow, 5.6 Beta).
- `Lumen Performance Guide →` xác nhận S30 (8 ms/4 ms, <100k instances, 0.4 roughness, probe-budget pop).
- `PCG generation modes generation radius →` xác nhận S26 (hierarchical cascade, radii, Cull Points Outside Actor Bounds).
- `Houdini heightfields masking scatter →` xác nhận S29.
- `Rule of Six weights →` xác nhận S01 (51/23/10/7/5/4).
- `Squirrel Eiserloh camera math GDC →` tại Pass 4 chỉ xác nhận sự tồn tại của S09. Đã đọc slide trong lần rà soát sau đó (mục 1.1).
- `SIGGRAPH Advances in Real-Time Rendering →` xác nhận S35.
- `80.lv modular kit trim sheet breakdown →` xác nhận S18.

## A.3 Gap còn lại (không tự bịa — cần mở lại)

1. **Nội dung nguồn.** Cần kiểm toàn bộ bài nói S02, S06 và bài cụ thể của S35. Xem mục 1.3. Kết quả đọc slide S07, S09, S17 và bài S32 nằm trong mục 1.1 và `sources[].verification_status`. Cả sáu nguồn rà soát lần này đều bị loại khỏi bằng chứng số.
2. **Benchmark đích**: HW-01…HW-03 đã có slot hiệu chuẩn. Các giá trị vẫn là `[NEEDS_HW_BENCHMARK]` đến khi có phép đo.
3. **Animation và bản giao**: AN-01…AN-05 và CD-01…CD-04 bổ sung rule và proof. Config màu, reference SDR/HDR và safe-zone 9:16 cần brief dự án phê duyệt.
4. PCG Biome Core/First Person Rendering được ghi nhận là **experimental/beta** tại thời điểm nguồn. Khóa version engine khi production.

## A.4 Quyết định phát hành

- **Trạng thái:** Xuất bản v1.4 — dùng được làm blocking gate.
- **Điều kiện tái duyệt:** đổi engine version, đổi genre/ratio/runtime, hoặc khi có profiling thực tế thay thế heuristic `[H]`.
- **Bắt buộc:** mỗi lần chạy production, ghi lại profile hiệu lực, phiên bản `rulebook.json` + hash vào render manifest.
