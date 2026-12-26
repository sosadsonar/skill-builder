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
    {"src": "shots/a", "long": 2.0, "view": "top"},
    {"src": "shots/b.mp4", "long": 1.8, "view": "top", "combo": "top_chain", "anchor": [3.1, 1.4]}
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
- `ease`: kiểu gia tốc, xem [bên dưới](#kiểu-gia-tốc-ease).
- `anchor` `[giây trên phim, giây trong clip]`: giữ khoảnh khắc đó đúng mốc dù tốc độ có đổi.

## Kiểu gia tốc: `ease`

Mỗi mốc nhận thêm `"ease"`: chuyển động chạy từ đầu tới cuối theo đường cong nào. Không ghi thì mỗi kỹ thuật giữ đường cong riêng của nó.

| `ease` | Cảm giác |
|---|---|
| `linear` | Đều từ đầu tới cuối |
| `in` | Vào chậm, càng về cuối càng nhanh |
| `out` | Vào nhanh, dừng êm |
| `in_out` | Chậm hai đầu, nhanh ở giữa |
| `overshoot` | Đi quá đích một chút rồi về |
| `bounce` | Chạm đích rồi nảy lại vài lần |
| `elastic` | Rung quanh đích như dây thun rồi đứng |
| `easeInSine` … `easeInOutBounce` | Ba mươi kiểu của thư viện, xem bảng dưới |
| `[x1, y1, x2, y2]` | Đường của bạn: bốn số Bezier như trong CSS và After Effects |

- Qua chỗ cắt, đường cong chạy xuyên cả hai cảnh: nửa đầu đưa cảnh cũ đi, nửa sau đưa cảnh mới vào.
- `hit_stop`, `speed_ramp`, `freeze` và `rewind` đổi thời gian. Đường nào có lúc đi lùi (`overshoot`, Back, Elastic, Bounce, hoặc bốn số ra ngoài khoảng 0 tới 1) sẽ làm phim chạy lùi một thoáng, nên bị báo lỗi. Muốn thử đúng cảm giác đó thì ghi `"force": true` ở mốc.
- `freeze`: `ease` là cách thời gian phanh lại, trong một phần ba quãng đứng. `rewind`: `ease` là cách phim lùi, quãng lùi không đổi. `drift`: `ease` là cách độ trôi hiện ra và lặng đi.
- Đổi `ease` không đổi các giá trị đã rút từ seed (độ xa, độ dài, hướng), chỉ đổi cách đi.

**Thư viện easing.** Tên và công thức theo [easings.net](https://easings.net) (Andrey Sitnik, Ivan Solovev; công thức gốc của Robert Penner). Ghép `ease` + `In`, `Out` hoặc `InOut` + tên họ, ví dụ `easeOutBack`. `x` đi từ 0 tới 1; cột công thức là kiểu `In`. `Out` là đường đó quay ngược: `1 − f(1 − x)`. `InOut` là nửa đầu `In`, nửa sau `Out`.

| Họ | `In` | Cảm giác |
|---|---|---|
| Sine | `1 − cos(πx/2)` | Nhẹ nhất, gần như đều |
| Quad | `x²` | Nhẹ |
| Cubic | `x³` | Vừa, dùng được cho gần hết mọi thứ |
| Quart | `x⁴` | Gắt |
| Quint | `x⁵` | Rất gắt |
| Expo | `2^(10x − 10)` | Đứng yên rồi phóng |
| Circ | `1 − √(1 − x²)` | Một đầu êm, đầu kia dựng đứng |
| Back | `2,70158x³ − 1,70158x²` | Lấy đà ngược 10 %, hoặc quá đích 10 % rồi về |
| Elastic | `−2^(10x − 10) · sin((10x − 10,75) · 2π/3)` | Rung như dây thun, quá đích tới 37 % |
| Bounce | bốn cung parabol, mỗi cung thấp hơn | Nảy như bóng rơi xuống sàn |

`InOut` của Back và Elastic dùng số khác (1,70158 · 1,525 và 2π/4,5) để hai lần vung không quá xa.

```bash
python3 scripts/keyframes.py eases easeOutBack             # từng điểm của một kiểu
python3 scripts/keyframes.py eases                         # các kiểu; thêm --json để giao diện vẽ hình minh họa
python3 scripts/keyframes.py make slide --ease overshoot
```

## Kỹ thuật

| GIF | Là gì | Dùng ở | Biến thể | Nên dùng khi | Tránh |
|---|---|---|---|---|---|
| [`punch_cut`](gif/punch_cut.gif) | Zoom giật qua chỗ cắt | cắt, trúng đòn | bounce, through | Hai cảnh cùng hướng vào một điểm; cú hạ rơi đúng chỗ cắt. | Cảnh A đã đứng yên, hoặc nguồn không đủ nét để phóng. |
| [`slide`](gif/slide.gif) | Trượt đẩy kèm nghiêng | cắt | push, overshoot | Chuyển động trong cảnh A đi cùng hướng trượt. | Hai cú hạ liền nhau: trượt làm mất trọng tâm. |
| [`whip`](gif/whip.gif) | Quất máy (whip pan) | cắt | even, late | Đổi địa điểm giữa hai pha; hướng ra trùng hướng vào. | Đổi góc máy, hoặc đang cần đọc vị trí. |
| [`roll_cut`](gif/roll_cut.gif) | Xoay qua chỗ cắt | cắt, drop | with, zoom | Hai cảnh nhìn từ trên ở hai nơi khác nhau; một hai lần mỗi phim. | Dùng liên tiếp. |
| [`smooth_shake`](gif/smooth_shake.gif) | Rung mượt qua chỗ cắt (smooth shake) | cắt, drop | sway, loop, roll | Nối hai pha cùng nhìn từ trên, cùng nhịp; hướng rung theo hướng đòn cuối của cảnh A. | Đổi góc máy, cảnh ngang tầm và cận cảnh; dùng cho mọi chỗ cắt. |
| [`flash_cut`](gif/flash_cut.gif) | Chớp sáng hoặc tối qua chỗ cắt | cắt, trúng đòn, drop | white, dark, burn | Chiêu lóe kín khung, sang một không gian khác. | Quá 3 lần trong một giây (nguy cơ co giật). |
| [`mask_reveal`](gif/mask_reveal.gif) | Mặt nạ mở ra cảnh mới | cắt, drop | iris, blade, spread | Mở từ vũ khí, chiêu, hoặc chỗ tướng gục. Cùng một cảnh với hai bản màu: map đổi theme hay trở về gốc. | Hai cảnh sáng tối giống nhau: không thấy ranh giới. |
| [`fore_wipe`](gif/fore_wipe.gif) | Vật tiền cảnh quét qua che chỗ cắt | cắt | rock, post | Máy đang đi ngang; đá, cây hay vai người lướt sát ống kính. | Tấm che không phủ kín khung ở đúng frame 0. |
| [`dissolve`](gif/dissolve.gif) ◦ | Hòa hai cảnh | cắt | even, glow | Thời gian trôi êm, hồi tưởng, nối cảnh lặng. | Giữa giao tranh: hai hình chồng nhau làm mất cú đánh. |
| [`morph`](gif/morph.gif) ◦ | Biến hình (morph) | cắt | flow | Hai hình cùng khung: sau match cut, hay cắt nhảy cùng một góc. | Hai cảnh khác hẳn nhau: chỉ còn là mờ chồng. |
| [`dip`](gif/dip.gif) ◦ | Tối dần rồi sáng lại | cắt | black, white | Hết một pha, sang pha khác hẳn; sau cú chết của mình. | Nhiều hơn vài lần mỗi phim: phim bị chia vụn. |
| [`wipe`](gif/wipe.gif) ◦ | Gạt ngang | cắt, drop | line, clock | Hai nơi cùng lúc, giọng vui, bản tin. | Cảnh cần thật: người xem thấy rõ bàn tay người dựng. |
| [`smash_cut`](gif/smash_cut.gif) ◦ | Lặng rồi nổ (smash cut) | cắt | hard, black | Từ cảnh lặng đập thẳng vào giao tranh, chỗ nhạc drop. | Cảnh trước đã ồn: không có im lặng thì không có cú đập. |
| [`hit_shake`](gif/hit_shake.gif) | Rung khi trúng đòn, tắt dần | trúng đòn, drop | kick, rattle, tilt | Ngay cú trúng đòn; hướng rung theo hướng đòn. | Rung suốt cảnh. |
| [`hit_kick`](gif/hit_kick.gif) | Nảy khung và tách màu khi trúng đòn | trúng đòn | both, punch, split | Cú đánh thường; nhẹ hơn rung nên dùng được nhiều hơn. | Chồng lên flash trắng. |
| [`hit_stop`](gif/hit_stop.gif) | Khựng hình ở đòn trúng | trúng đòn | hold, catch | Đòn cận chiến nặng. | Vắt qua chỗ cắt, hoặc khi nhạc đang chạy đều. |
| [`freeze`](gif/freeze.gif) ◦ | Đứng hình | trúng đòn, drop | push, still | Giới thiệu tướng, đặt chữ lên hình, chốt cú hạ cuối. | Giữa pha đang chạy theo nhạc. |
| [`rewind`](gif/rewind.gif) ◦ | Tua ngược rồi xem lại | trúng đòn, drop | again, slow | Cú hạ nhanh quá, người xem cần nhìn lại. | Hơn một lần mỗi phim; cú đánh nằm sát đầu cảnh. |
| [`speed_ramp`](gif/speed_ramp.gif) | Đổi tốc độ quanh cú đánh | trúng đòn, drop | land, rush, after | Khoảnh khắc đáng xem lại nhất của một pha. | Cận cảnh; cú nào cũng chậm thì không cú nào đáng nhớ. |
| [`drift`](gif/drift.gif) | Trôi máy êm như cầm tay | cảnh lặng | hand, float | Cảnh tĩnh, chân dung trước giao tranh. | Nhanh hơn một nhịp mỗi giây: thành run máy. |
| [`parallax`](gif/parallax.gif) | Parallax nhiều lớp | cảnh lặng | push, side, rise | Mở đầu, chân dung, ảnh nền tách lớp. | Cảnh 3D đã có máy di chuyển thật. |

◦ Chỉ có khi bạn ghi `use`. `plan` không tự chọn các kỹ thuật này, vì chúng nói với người xem một điều (hết pha, xem lại, đứng lại mà nhìn) chứ không chỉ nối hai hình.

Công thức của các kỹ thuật đó, với `m` là phần của cảnh sau trong hình:

| Kỹ thuật | Công thức |
|---|---|
| `dissolve` | `m` đi từ 0 tới 1 trong `long` giây, một nửa trước chỗ cắt, một nửa sau. Hình = A(1 − m) + B·m. `glow`: chỗ sáng của B có `m` lớn hơn, tối đa `deep` |
| `morph` | `m` như `dissolve`. Tìm chuyển động từng điểm từ A sang B và ngược lại (optical flow), kéo A đi `m` phần đường, kéo B lùi `1 − m` phần, rồi hòa hai hình đã kéo. Chỗ hai hình kéo ra lệch nhau quá 6 % độ sáng thì chuyển dần về `dissolve` |
| `dip` | Tối dần `up` giây, giữ tối `hold` giây quanh chỗ cắt, sáng lại `down` giây. `down` dài hơn `up` vì mắt cần thời gian đọc cảnh mới |
| `wipe` | B hiện ở nơi có `f < m`. `line`: `f` là vị trí theo hướng `direction`. `clock`: `f` là góc quanh tâm chia cho 360° |
| `smash_cut` | Tiếng lặng dần trong 30 % đầu của `quiet` giây rồi im hẳn tới chỗ cắt (track `hush`, 0 tới 1, dành cho phần tiếng). Cảnh mới vào to hơn `deep`, dội `far` bề ngang theo `direction`, lắng trong `after` giây. `black`: hình tối hẳn `hold` giây ngay trước chỗ cắt |
| `freeze` | Tốc độ 0 trong `still` giây rồi về 1. `push`: phóng thêm `deep` trong lúc đứng |
| `rewind` | Chạy tiếp `wait` giây cho thấy đòn trúng, lùi `back` giây phim với tốc độ −`fast`, rồi chạy lại ở tốc độ 1 (`again`) hoặc 0,45 (`slow`) |

**Smooth shake khác rung trúng đòn ở đâu:** `hit_shake` nhanh (9–14 lần/giây) và nhỏ (0,4–1,4% bề ngang), bật ra ở cú đánh rồi tắt. `smooth_shake` chậm (3–5,5 lần/giây) và rộng (4–12%), lớn dần tới chỗ cắt rồi tắt ở cảnh sau. Hai cảnh đi chung một đường cong, chỗ cắt rơi vào lúc hình đi nhanh nhất nên bị nhòe che mất.

## Góc máy nào dùng kỹ thuật nào

Tool chỉ chọn trong bảng này. Khai góc máy cho từng clip: `"view": "top"`, `"side"`, `"close"` hoặc `"eyes"`. Máy đổi góc giữa cảnh thì ghi hai góc, đầu và cuối: `["top", "side"]`. Ghi `use` sai góc thì báo lỗi kèm danh sách hợp; `"force": true` để vẫn dùng.

| `view` | Là góc nào |
|---|---|
| `top` | Nhìn từ trên hoặc chéo cao, máy chúc từ 30° trở lên |
| `side` | Ngang tầm, máy chúc dưới 30°, thấy cả người (tướng cao dưới 60% khung) |
| `close` | Cận cảnh, chân dung (tướng cao từ 60% khung) |
| `eyes` | Góc nhìn thứ nhất |

| Chuyển cảnh | trên → trên | ngang → ngang | cận → cận | ngang → cận | cận → ngang | đổi góc khác |
|---|---|---|---|---|---|---|
| `punch_cut` | được | **hợp** | ít | **hợp** | – | – |
| `slide` | **hợp** | ít | – | – | – | – |
| `whip` | được | **hợp** | – | – | – | – |
| `roll_cut` | **hợp** | – | – | – | – | – |
| `smooth_shake` | **hợp** | – | – | – | – | – |
| `flash_cut` | được | được | được | – | – | khi chiêu phủ kín khung |
| `mask_reveal` | **hợp** | ít | ít | – | – | khi chiêu phủ kín khung |
| `fore_wipe` | – | **hợp** | **hợp** | **hợp** | **hợp** | – |
| `dissolve`, `dip`, `wipe` | được | được | được | được | được | được |
| `morph` | được | được | được | – | – | – |

| Trúng đòn, cảnh lặng | nhìn từ trên | ngang tầm | cận cảnh | góc nhìn thứ nhất |
|---|---|---|---|---|
| `hit_shake` | **hợp** | được | ít, lực tối đa 0,4 | được, lực tối đa 0,5 |
| `hit_kick` | **hợp** | **hợp** | được, lực tối đa 0,5 | được, lực tối đa 0,5 |
| `hit_stop` | ít | **hợp** | **hợp** | – |
| `freeze` | được | được | được | ít |
| `rewind` | được | được | ít | ít |
| `speed_ramp` | **hợp** | **hợp** | – | – |
| `drift` | được | **hợp** | **hợp** | – |
| `parallax` | – | được | **hợp** | – |

**Đổi góc máy thì cắt trơn.** Từ trên xuống ngang tầm, hay ra vào góc nhìn thứ nhất, bản thân góc máy đã là thay đổi lớn. Chỉ khi có chiêu phủ kín khung đúng chỗ cắt (mốc ghi `"burst": true`) mới dùng `flash_cut` hoặc `mask_reveal`.

Vì sao, đo trên 15 cảnh của một phim:

| | nhìn từ trên | ngang tầm | cận cảnh |
|---|---|---|---|
| Rìa xa nhất của khung cách máy gấp mấy lần tướng | 1,2 | 18 | 26 |
| Tướng đi nhanh nhất trên khung, tính bằng chiều cao người mỗi giây | 1,44 | 0,66 | 0,03 |

- Rung, trượt và xoay ở hậu kỳ dịch cả khung như một tấm phẳng. Nhìn từ trên thì gần và xa gần như bằng nhau, nên giống máy thật đang di chuyển. Ở ngang tầm và cận cảnh, máy thật sẽ làm tướng dịch nhiều hơn nền; dịch đều cả hai thì trông như lắc một tấm ảnh.
- Đổi tốc độ chỉ thấy rõ khi tướng đi được một quãng trên khung. Cận cảnh thì máy bám theo người nên gần như không thấy. Muốn chậm ở cận cảnh, hãy render slow-motion cả cảnh.
- Hai số đo trên là lý do chặn rung, trượt, xoay và đổi tốc độ. Các ô còn lại, cùng mức "được" và "ít", là đánh giá bằng mắt trên hình dựng thử; thấy không hợp thì sửa `suits` trong `techniques.json`.

Tra nhanh: `python3 scripts/keyframes.py suits top` hoặc `suits side close`.

## Combo

Ghi `"combo": "top_chain"` vào clip, tool áp cả bộ cho chỗ cắt vào clip đó và các mốc bên trong. Xem cả chín: [sheet/combos.jpg](sheet/combos.jpg).

| Combo | Dùng cho góc | Chỗ cắt | Trúng đòn | Cú hạ mạnh (từ 0,8) | Cảnh lặng | Khi nào |
|---|---|---|---|---|---|---|
| [`top_chain`](gif/combo_top_chain.gif) | top | `smooth_shake.sway` hoặc `smooth_shake.loop` | `hit_shake.kick` hoặc `hit_kick.punch` | `speed_ramp.land` + `hit_shake.rattle` | `drift.float` | Giao tranh liên tiếp trên bản đồ; khung chỉ dịch và xoay nhẹ nên vẫn đọc được vị trí. |
| [`top_travel`](gif/combo_top_travel.gif) | top | `whip.late` hoặc `slide.overshoot` | `hit_kick.punch` | `hit_shake.kick` | `drift.float` | Hai pha ở hai nơi, hướng quất theo hướng tướng chạy. |
| [`top_velocity`](gif/combo_top_velocity.gif) | top | `smooth_shake.sway` | `hit_kick.punch` | `speed_ramp.rush` | `drift.float` | Tướng đi được quãng dài trên khung nên thấy rõ nhanh, chậm; mỗi pha một lần đổi tốc độ. |
| [`melee_side`](gif/combo_melee_side.gif) | side | `punch_cut.bounce` | `hit_shake.kick` hoặc `hit_kick.both` | `hit_stop.hold` + `hit_shake.kick` | `drift.hand` | Đòn chạm người nhìn rõ: khựng rồi giật theo hướng đòn. |
| [`side_to_face`](gif/combo_side_to_face.gif) | side, close | `punch_cut.through` | `hit_kick.split` | `hit_stop.hold` | `drift.hand` | Cùng một tướng, cùng hướng nhìn, chỉ tiến gần lại. |
| [`portrait`](gif/combo_portrait.gif) | close | `fore_wipe.rock` | `hit_kick.split` | `hit_stop.hold` | `drift.hand` | Mở đầu, trước và sau giao tranh. Muốn chậm thì render slow-motion cả cảnh, đừng đổi tốc độ giữa cảnh. |
| [`change_angle`](gif/combo_change_angle.gif) | top, side, close, eyes | cắt trơn | `hit_kick.punch` | `hit_shake.kick` | `drift.hand` | Từ trên xuống ngang tầm, ra vào góc nhìn thứ nhất: cắt trơn, đúng lúc động tác bắt đầu. |
| [`burst_change`](gif/combo_burst_change.gif) | top, side, close, eyes | `flash_cut.white` | `hit_kick.split` | `hit_shake.kick` | `drift.hand` | Chiêu phủ kín khung đúng chỗ cắt; mốc phải ghi "burst": true. |
| [`theme_turn`](gif/combo_theme_turn.gif) | top | `mask_reveal.spread` | `hit_kick.punch` | `hit_shake.tilt` | `drift.float` | Cùng cảnh, hai bản màu; loang từ chỗ tướng ra chiêu hoặc gục. |

## Phong cách

Cùng clip, cùng mốc, bốn phong cách: [gif/styles.gif](gif/styles.gif), [sheet/styles.jpg](sheet/styles.jpg).

| `style` | Cảm giác | Hay chọn nhất | Tỉ lệ mốc để trống |
|---|---|---|---|
| `hype` | Nhanh, giật, mỗi cú hạ một cú nảy | punch_cut, hit_shake, hit_kick | 15% cắt, 0% trúng đòn |
| `velocity` | Nhịp nằm ở tốc độ: nhanh, khựng, nhanh | speed_ramp, smooth_shake, hit_stop | 30% cắt, 0% trúng đòn |
| `cinematic` | Êm, ít can thiệp, để góc máy kể chuyện | fore_wipe, hit_shake, mask_reveal | 55% cắt, 35% trúng đòn |
| `theme` | Chiêu và chất liệu của tướng làm chuyển cảnh | mask_reveal, flash_cut, hit_shake | 25% cắt, 15% trúng đòn |

Bảng tính cho các cảnh cùng góc máy; đổi góc thì theo bảng góc máy ở trên. Mốc để trống là cắt trơn hoặc không thêm hiệu ứng, để những chỗ còn lại nổi lên. Mốc có `strength` từ 0,9 không bao giờ bị bỏ trống. Tỉ lệ là trung bình trên nhiều seed, từng phim có thể lệch.

## Velocity: cả clip chạy chậm, vọt theo nhịp

Đây là kiểu của video ngắn: clip chạy rất chậm, tới mỗi nhịp thì vọt nhanh khoảng 0,3 giây, kèm phóng vào, rung nhẹ và nhòe chuyển động. Nó thuộc về một clip chứ không thuộc về một mốc, nên không nằm trong bảng kỹ thuật ở trên. `speed_ramp` thì ngược lại: đang chạy thường, chậm một lần ở cú đánh.

```json
{"clips": [{"name": "duel", "src": "duel", "fps": 60, "long": 2.6, "view": "top", "velocity": {"slow": 0.2, "zoom": 0.05}}], "beats": [0.4, 0.86, 1.32]}
```

- `"velocity": {}` là đủ, giá trị nào không ghi thì rút theo seed trong khoảng ở `techniques.json`, mục `velocity`: `slow`, `wide`, `soft`, `zoom`, `shake`, `blur`, `every`, và `strength`.
- `beats` là giây trên phim. Không có thì các lần vọt cách đều nhau `every` giây.
- Giữa hai lần vọt, clip đi được đúng bằng lúc chạy đều, nên độ dài, chỗ cắt, cú đánh và âm thanh giữ nguyên chỗ.
- Trong clip có `velocity`, `hit_stop` và `speed_ramp` tự nhường.
- Hợp với cảnh từ trên cao. Cận cảnh thì có cảnh báo: gần như không có gì đi qua khung để thấy tốc độ.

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

`keyframe_render.py --clock clock.json` ghi lại mỗi frame của phim đang chiếu giây nào của clip nào, để âm thanh chạy theo chỗ đổi tốc độ. `--jobs` là số tiến trình chạy cùng lúc.

Mỗi hiệu ứng do `make` sinh ra có sẵn `margin` của riêng nó. `keyframe_render.py` tự phóng vừa đủ và báo phần hình bị hở.

## Slow-motion cần đủ hình

fps nguồn ≥ fps giao / tốc độ chậm nhất. Phim 30 fps chậm 0,3 lần cần nguồn 100 fps. Thiếu hình thì `keyframe_render.py` tự tạo hình ở giữa bằng optical flow; ghi `"between": false` trong phim để tắt. Chỉ cần render dày ở vài giây quanh cú đánh.

So với hình thật của nguồn 120 fps (27 hình 1920 × 1080, dùng nguồn rút còn 30 fps): hình tạo thêm đạt 27,8 dB, thấp nhất 19,5; lấy hình gần nhất đạt 21,8; trộn mờ hai hình đạt 23,8. Vật đi nhanh vẫn mềm, nên nguồn dày hơn vẫn đẹp hơn.

Khi không ai chỉ định, `plan` chỉ tự chọn `speed_ramp` nếu clip có ít nhất gấp đôi số hình của phim (`"fps"` của clip) và mốc kế tiếp cách từ 0,6 giây. Ghi `"use": "speed_ramp"` thì vẫn được dùng, kèm cảnh báo từ một hình phải tạo ra bao nhiêu frame.

## Đưa sang phần mềm khác

- **Mọi phần mềm:** `keyframes.py frames k.json` ghi CSV, mỗi dòng một frame.
- **Có Bezier:** bốn số trong mỗi key là cubic Bezier kiểu CSS, dẫn tới key đó.
- `x` là tỉ lệ bề ngang, `y` là tỉ lệ bề dọc, `rot` và `skew` là độ, `scale` 1 là cỡ gốc. `a.` là hình trước chỗ cắt, `b.` là hình sau, frame 0 là mốc.
- Chưa thử nhập vào After Effects hay Premiere. Hiện chắc chắn dùng được là file `.mp4`, `.mov` và chuỗi PNG.

## Thêm kỹ thuật vào thư viện

1. Thêm một mục trong `techniques.json`: `for`, `use`, `avoid`, `variants`, và mỗi thông số `[thấp, cao, đơn vị, phụ thuộc]`.
2. Viết một hàm cùng tên trong `scripts/keyframes.py`, trả về các track, rồi thêm vào `MAKERS`. Kỹ thuật cần soi gương mép thì thêm vào `MIRROR`.
3. Điền `suits`: hợp với cặp góc nào (`cuts`) hoặc góc nào (`at`), rồi thêm trọng số cho từng phong cách nếu muốn nó được chọn nhiều hay ít hơn mức 1.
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
