# Keyframe cho chuyển cảnh và cú đánh

Tool sinh keyframe cho hậu kỳ từ các mốc bạn cho sẵn. Mỗi thông số là một **khoảng**, không phải một con số. Giá trị cụ thể tùy lực của cú đánh, khoảng trống tới mốc bên cạnh, phong cách và một phần ngẫu nhiên lấy từ seed. Cùng đầu vào và cùng seed luôn cho cùng kết quả; đổi seed thì ra bản khác.

Xem GIF trước khi chọn kỹ thuật. Mỗi GIF đặt các biến thể cạnh nhau, chạy tốc độ thật rồi chậm 4 lần, kèm đường cong. Muốn đọc từng frame thì mở `sheet/<kỹ thuật>.jpg`. Hình lấy từ các shot của một phim dựng từ replay.

## Dùng nhanh

```bash
python3 scripts/keyframes.py list                                             # các kỹ thuật và khoảng giá trị
python3 scripts/keyframes.py make hit_shake --strength .8 --seed film:3 -o k.json
python3 scripts/keyframes.py plan marks.json --style velocity -o edit.json     # chọn và sinh cho mọi mốc
python3 scripts/keyframe_render.py edit.json out.mp4                           # .mp4, .mov hoặc thư mục PNG
python3 scripts/keyframe_render.py edit.json --check                           # chỉ kiểm, không xuất
```

`keyframes.py` chỉ cần Python. Phần dựng hình cần thêm numpy, OpenCV và ffmpeg; phần làm GIF cần thêm Pillow.

## Mốc: `marks.json`

```json
{
  "fps": 30, "size": [1920, 1080], "seed": "phim-01", "style": "hype",
  "clips": [
    {"src": "shots/a", "long": 2.0},
    {"src": "shots/b.mp4", "long": 1.8, "anchor": [3.1, 1.4]}
  ],
  "marks": [
    {"at": 2.0, "kind": "cut", "direction": 180, "strength": 0.6},
    {"at": 3.1, "kind": "hit", "direction": 25, "focus": [0.4, 0.6], "strength": 0.9}
  ]
}
```

- `at`: giây trên phim. Mốc nhạc do người dựng tự ghi (ví dụ drop ở 12,4 s), mốc trúng đòn lấy từ dữ liệu trận. Tool không dò beat.
- `kind`: `cut` (cắt), `hit` (trúng đòn), `drop`, `calm` (cảnh lặng, thêm `long` là số giây). Thêm `"cut": true` khi cú đánh trùng chỗ cắt.
- `direction`: hướng chuyển động trên màn hình, 0 là sang phải, 90 là xuống. `focus`: điểm đứng yên, tính theo tỉ lệ khung.
- `strength`: 0 là chạm nhẹ, 1 là cú hạ quan trọng nhất phim.
- Muốn tự quyết thì ghi `use` (tên kỹ thuật hoặc `"none"`), `variant`, `set`; các giá trị này thắng phần ngẫu nhiên.
- `anchor` `[giây trên phim, giây trong clip]`: giữ khoảnh khắc đó đúng mốc dù tốc độ có đổi.

## Kỹ thuật

| GIF | Là gì | Dùng ở | Biến thể | Nên dùng khi | Tránh |
|---|---|---|---|---|---|
| [`punch_cut`](gif/punch_cut.gif) | Zoom giật qua chỗ cắt | cắt, trúng đòn | bounce, through | Hai cảnh cùng hướng vào một điểm; cú hạ rơi đúng chỗ cắt. | Cảnh A đã đứng yên, hoặc nguồn không đủ nét để phóng. |
| [`slide`](gif/slide.gif) | Trượt đẩy kèm nghiêng | cắt | push, overshoot | Chuyển động trong cảnh A đi cùng hướng trượt. | Hai cú hạ liền nhau: trượt làm mất trọng tâm. |
| [`whip`](gif/whip.gif) | Quất máy (whip pan) | cắt | even, late | Đổi địa điểm giữa hai pha; hướng ra trùng hướng vào. | Đang cần đọc vị trí ở top-down. |
| [`roll_cut`](gif/roll_cut.gif) | Xoay qua chỗ cắt | cắt, drop | with, zoom | Đổi vai hoặc đổi không gian; một hai lần mỗi phim. | Dùng liên tiếp. |
| [`smooth_shake`](gif/smooth_shake.gif) | Rung mượt qua chỗ cắt (smooth shake) | cắt, drop | sway, loop, roll | Nối hai pha cùng nhịp; hướng rung theo hướng đòn cuối của cảnh A. | Cảnh cần đọc vị trí ngay sau chỗ cắt; dùng cho mọi chỗ cắt. |
| [`flash_cut`](gif/flash_cut.gif) | Chớp sáng hoặc tối qua chỗ cắt | cắt, trúng đòn, drop | white, dark, burn | Chiêu lóe kín khung, sang một không gian khác. | Quá 3 lần trong một giây (nguy cơ co giật). |
| [`mask_reveal`](gif/mask_reveal.gif) | Mặt nạ mở ra cảnh mới | cắt, drop | iris, blade, spread | Mở từ vũ khí, chiêu, hoặc chỗ tướng gục. Cùng một cảnh với hai bản màu: map đổi theme hay trở về gốc. | Hai cảnh sáng tối giống nhau: không thấy ranh giới. |
| [`fore_wipe`](gif/fore_wipe.gif) | Vật tiền cảnh quét qua che chỗ cắt | cắt | rock, post | Máy đang đi ngang; đá, cây hay vai người lướt sát ống kính. | Tấm che không phủ kín khung ở đúng frame 0. |
| [`hit_shake`](gif/hit_shake.gif) | Rung khi trúng đòn, tắt dần | trúng đòn, drop | kick, rattle, tilt | Ngay cú trúng đòn; hướng rung theo hướng đòn. | Rung suốt cảnh. |
| [`hit_kick`](gif/hit_kick.gif) | Nảy khung và tách màu khi trúng đòn | trúng đòn | both, punch, split | Cú đánh thường; nhẹ hơn rung nên dùng được nhiều hơn. | Chồng lên flash trắng. |
| [`hit_stop`](gif/hit_stop.gif) | Khựng hình ở đòn trúng | trúng đòn | hold, catch | Đòn cận chiến nặng. | Vắt qua chỗ cắt, hoặc khi nhạc đang chạy đều. |
| [`speed_ramp`](gif/speed_ramp.gif) | Đổi tốc độ quanh cú đánh | trúng đòn, drop | land, rush, after | Khoảnh khắc đáng xem lại nhất của một pha. | Cú nào cũng chậm thì không cú nào đáng nhớ. |
| [`drift`](gif/drift.gif) | Trôi máy êm như cầm tay | cảnh lặng | hand, float | Cảnh tĩnh, chân dung trước giao tranh. | Nhanh hơn một nhịp mỗi giây: thành run máy. |
| [`parallax`](gif/parallax.gif) | Parallax nhiều lớp | cảnh lặng | push, side, rise | Mở đầu, chân dung, ảnh nền tách lớp. | Cảnh 3D đã có máy di chuyển thật. |

**Smooth shake khác rung trúng đòn ở đâu:** `hit_shake` nhanh (9–14 lần/giây) và nhỏ (0,4–1,4% bề ngang), bật ra ở cú đánh rồi tắt. `smooth_shake` chậm (3–5,5 lần/giây) và rộng (4–12%), lớn dần tới chỗ cắt rồi tắt ở cảnh sau. Hai cảnh đi chung một đường cong, chỗ cắt rơi vào lúc hình đi nhanh nhất nên bị nhòe che mất.

## Phong cách

Cùng clip, cùng mốc, bốn phong cách: [gif/styles.gif](gif/styles.gif), [sheet/styles.jpg](sheet/styles.jpg).

| `style` | Cảm giác | Hay chọn nhất | Tỉ lệ mốc để trống |
|---|---|---|---|
| `hype` | Nhanh, giật, mỗi cú hạ một cú nảy | punch_cut, hit_shake, hit_kick | 15% cắt, 0% trúng đòn |
| `velocity` | Nhịp nằm ở tốc độ: nhanh, khựng, nhanh | speed_ramp, smooth_shake, hit_stop | 30% cắt, 0% trúng đòn |
| `cinematic` | Êm, ít can thiệp, để góc máy kể chuyện | fore_wipe, hit_shake, mask_reveal | 55% cắt, 35% trúng đòn |
| `theme` | Chiêu và chất liệu của tướng làm chuyển cảnh | mask_reveal, flash_cut, hit_shake | 25% cắt, 15% trúng đòn |

Mốc để trống là cắt trơn hoặc không thêm hiệu ứng, để những chỗ còn lại nổi lên. Mốc có `strength` từ 0,9 không bao giờ bị bỏ trống. Tỉ lệ là trung bình trên nhiều seed, từng phim có thể lệch.

## Phần dư quanh khung

Khi khung rung, trượt hoặc xoay, hình phải lớn hơn khung một chút, nếu không sẽ hở mép đen. Bảng dưới đo bằng 60 seed cho mỗi ô. Số đầu là mức giữa khi lực nhẹ (0,2), số cuối là mức mà 95% trường hợp không vượt khi lực mạnh (0,9), "giữa" là lực 0,5.

| Hiệu ứng | 16:9 | 2,39:1 | 9:16 |
|---|---|---|---|
| `slide overshoot` | 3,5–7,0% (giữa 4,8%) | 3,5–7,0% (giữa 4,8%) | 3,5–11,5% (giữa 4,9%) |
| `hit_shake kick` | 1,8–6,1% (giữa 2,9%) | 2,4–8,2% (giữa 3,9%) | 1,3–4,0% (giữa 2,0%) |
| `hit_shake rattle` | 1,5–6,2% (giữa 2,4%) | 2,0–8,4% (giữa 3,3%) | 1,0–4,1% (giữa 1,6%) |
| `hit_shake tilt` | 2,0–6,7% (giữa 3,2%) | 2,6–9,0% (giữa 4,3%) | 1,8–5,8% (giữa 2,9%) |
| `drift hand` | 0,9–2,6% (giữa 1,3%) | 1,1–3,6% (giữa 1,8%) | 0,8–2,4% (giữa 1,2%) |
| `drift float` | 1,0–3,2% (giữa 1,6%) | 1,4–4,3% (giữa 2,1%) | 0,3–1,0% (giữa 0,5%) |
| `parallax push` | 0 | 0 | 0 |
| `parallax side` | 6,9–15,0% (giữa 9,9%) | 6,9–15,0% (giữa 9,9%) | 6,9–15,0% (giữa 9,9%) |
| `parallax rise` | 10,7–22,5% (giữa 15,2%) | 10,7–22,5% (giữa 15,2%) | 10,7–22,5% (giữa 15,2%) |

Các kỹ thuật khác bằng 0: zoom chỉ phóng vào, còn `whip`, `roll_cut` và `smooth_shake` lấy hình soi gương ở mép vì đang nhòe.

- **Đã kiểm bằng pixel** trên clip 1920 × 804 (6 hiệu ứng × 6 lần): không có phần dư thì 36/36 lần hở mép; có 70% phần dư thì 27/36 lần vẫn hở; đủ phần dư tính ra thì 0/36.
- **Tính cho cả phim:** khung 16:9 chỉ có cú đánh thì 2–7%; trôi máy chồng lên cú đánh thì tới khoảng 10%. `parallax side` và `rise` cần 7–23% nên hãy render plate riêng.
- **Phóng to hay render rộng hơn:** so với hình render đúng cỡ, phóng 1,10 lần giữ gần như đủ chi tiết (98–103%), 1,20 lần còn 92–99%, 1,50 lần còn 84–93%, 2 lần còn 67–89%. Dưới khoảng 10% thì cứ phóng to, trên đó mới đáng render rộng hơn. Đo trên 18 hình của một phim vốn hơi mềm; hình sắc nét hơn có thể mất nhiều hơn.

Mỗi hiệu ứng do `make` sinh ra có sẵn `margin` của riêng nó. `keyframe_render.py` tự phóng vừa đủ và báo phần hình bị hở.

## Slow-motion cần đủ hình

fps nguồn ≥ fps giao / tốc độ chậm nhất. Phim 30 fps chậm 0,3 lần cần nguồn 100 fps; nguồn 30 fps thì mỗi hình đứng lại 3–4 frame. Chỉ cần render dày ở vài giây quanh cú đánh.

## Đưa sang phần mềm khác

- **Mọi phần mềm:** `keyframes.py frames k.json` ghi CSV, mỗi dòng một frame.
- **Có Bezier:** bốn số trong mỗi key là cubic Bezier kiểu CSS, dẫn tới key đó.
- `x` là tỉ lệ bề ngang, `y` là tỉ lệ bề dọc, `rot` và `skew` là độ, `scale` 1 là cỡ gốc. `a.` là hình trước chỗ cắt, `b.` là hình sau, frame 0 là mốc.
- Chưa thử nhập vào After Effects hay Premiere. Hiện chắc chắn dùng được là file `.mp4`, `.mov` và chuỗi PNG.

## Thêm kỹ thuật vào thư viện

1. Thêm một mục trong `techniques.json`: `for`, `use`, `avoid`, `variants`, và mỗi thông số `[thấp, cao, đơn vị, phụ thuộc]`.
2. Viết một hàm cùng tên trong `scripts/keyframes.py`, trả về các track, rồi thêm vào `MAKERS`. Kỹ thuật cần soi gương mép thì thêm vào `MIRROR`.
3. Thêm trọng số cho từng phong cách nếu muốn nó được chọn nhiều hay ít hơn mức 1.
4. Dựng GIF bằng lệnh bên dưới, thêm file vào `FILES` của `scripts/bootstrap.py` và một dòng trong bảng trên.
5. Chạy `python3 scripts/bootstrap.py`. Test tự kiểm kỹ thuật mới: cùng seed ra cùng kết quả, giá trị trong khoảng, đầu cuối đứng yên, đủ phần dư, có GIF.

## Làm lại GIF với clip của bạn

```bash
python3 scripts/keyframe_showcase.py footage.json keyframes [kỹ thuật ...] [--seed khác]
python3 scripts/keyframe_showcase.py footage.json keyframes --styles --films thu_muc
```

```json
{
  "fps": 30, "size": [1920, 1080], "folder": "~/clips",
  "scenes": {
    "whip": {"a": ["shot-a", 1.6], "b": ["shot-b", 0.9], "direction": 175, "strength": 0.7}
  },
  "film": {"seed": "demo", "clips": [], "marks": []}
}
```

`a` và `b` là `[tên clip, giây của mốc trong clip]`. Kỹ thuật cho cú đánh chỉ cần một clip. `film` có cùng dạng với `marks.json` và dùng cho `--styles`.
