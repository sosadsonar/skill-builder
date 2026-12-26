# Chuyển động máy

29 chuyển động máy quay ảo viết thành công thức. Bạn chọn một khung hình (đứng đâu, nhìn từ góc nào), tool trả về đường đi của máy từ khung hình đó. Mỗi công thức chỉ có một núm `amount` từ 0 tới 1 và một nút đổi chiều `flip`.

Danh sách bắt đầu từ trang [camera movements của Morphic](https://morphic.com/resources/shots/camera-movements). Mỗi mục trên trang đó có hình vẽ chỗ đặt máy, nhìn từ trên hoặc từ bên, kèm tiêu cự ống kính. Con số trong các hình đó đã được đọc ra và quy về `amount` của tool này. Công thức thì viết lại cho cảnh 3D và đã thử trên trận MOBA dựng lại bằng 3D.

## Dùng nhanh

```bash
python3 scripts/camera_moves.py list                                  # tên, công thức, khi nào dùng
python3 scripts/camera_moves.py suits side --long 1.5                 # mẫu hợp với góc ngang trong 1,5 giây
python3 scripts/camera_moves.py setup crane --pose pitch=9,distance=7,fov=50 --svg hinh   # máy đứng đâu lúc đầu, lúc cuối; vẽ từ trên và từ bên
python3 scripts/camera_moves.py make dolly_zoom --pose yaw=20,pitch=9,distance=7,fov=50,lift=1.5 --long 2 --flip
```

`make` trả về các mốc `w` từ 0 tới 1, mỗi mốc có đủ `yaw`, `pitch`, `distance`, `fov`, `lift`, `roll`, `side`, `ahead`. Đi giữa các mốc bằng đường cong đơn điệu bậc ba trên thời gian đã làm êm, chỉ dừng ở hai đầu; hàm `at()` trong script là bản mẫu để chép sang phần mềm khác.

Những chỗ sau lấy từ dữ liệu trận, đừng đoán:

- `--hit`: lúc trúng đòn, cho `crash_zoom`.
- `--focus 7,15`: khoảng cách từ máy tới hai người, cho `rack_focus`.
- `subject` (chỉ gọi từ Python): đường đi của tướng, cho `tripod`.
- `turn`: hướng lưng của tướng, cho `tracking` và `leading`. Hai mẫu này tính góc từ hướng tướng chạy.

Hai mẫu cần phần mềm dựng làm thêm một việc. `time_slice` cần trận đứng yên ở một giây trong khi máy vẫn đi. `pov` cần gắn máy vào đầu tướng.

## Ký hiệu

- `a` là `amount`. `t` là thời gian 0 tới 1, `u = t²(3 − 2t)`, `c = u − 1/2`. `s` là 1, đổi chiều thì là −1.
- `y0 p0 d0 f0 l0`: góc xoay, độ cao, khoảng cách, FOV ngang và độ cao điểm ngắm của khung hình đã chọn.
- `W = 2 d0 tan(f0/2)`: bề ngang của cảnh tại chỗ tướng đứng, tính bằng mét. Nhờ nó, lia và trượt nhìn như nhau dù máy gần hay xa.
- Khoảng cách và ống kính đi theo cấp số nhân, để nửa đầu và nửa sau trông nhanh như nhau.
- `keeps` trong [moves.json](moves.json) cho biết khung hình đã chọn hiện ra ở giữa cảnh hay cuối cảnh.

## Các mẫu

★ là phần thêm so với trang gốc.

Cột **Đặt máy** tính cho khung hình `pitch=9, distance=7, fov=50, lift=1.4`, tướng quay lưng về phía máy. "Sau", "phải", "cao" đếm từ chân tướng, đầu cảnh → cuối cảnh. Milimét là tiêu cự trên máy full-frame: `F = 18 / tan(f/2)`. Dòng `amount` là mức cho ra chuyển động giống hình vẽ của Morphic; mức thường dùng trong phim nhẹ hơn và nằm ở `usual` trong moves.json. Trong GIF, hai ô nhỏ là cùng chỗ đặt máy đó nhìn từ trên và từ bên.

| Xem | Tên | Công thức | Đặt máy (mét) | Hợp khi | Tránh khi |
|---|---|---|---|---|---|
| ![still](gif/still.gif) | `still`<br>**Đứng yên** | `y0 p0 d0 f0` | sau 6,9, cao 2,5; 39 mm | Để hành động tự kể: đấu tay đôi nhìn từ trên, khoảng lặng. | Cảnh dài hơn 4 giây mà trong khung không có gì đổi. |
| ![in](gif/in.gif) | `in`<br>**Tiến vào** | `d = d0 e^(-a c)` | sau 10,0, cao 3,0 → sau 4,8, cao 2,2; 39 mm<br>`amount` 0,74 | Dồn căng trước cú hạ. | Máy đã sát nhân vật. |
| ![out](gif/out.gif) | `out`<br>**Lùi ra** | `d = d0 e^(a c)` | sau 4,8, cao 2,2 → sau 10,0, cao 3,0; 39 mm<br>`amount` 0,74 | Cho thấy còn lại một mình; kết phim. | Ngay lúc trúng đòn. |
| ![left](gif/left.gif) | `left`<br>**Vòng trái** | `yaw = y0 - 90 a c` | sau 4,9, phải 4,9, cao 2,5 → sau 4,9, trái 4,9, cao 2,5; 39 mm | Lộ mặt khác của tướng, nền trôi phía sau. | Nhìn từ trên: cả map xoay, mất phương hướng. |
| ![right](gif/right.gif) | `right`<br>**Vòng phải** | `yaw = y0 + 90 a c` | sau 4,9, trái 4,9, cao 2,5 → sau 4,9, phải 4,9, cao 2,5; 39 mm | Như vòng trái. | Vượt qua đường nối hai tướng: hai bên đổi chỗ. |
| ![up](gif/up.gif) | `up`<br>**Lên cao** | `pitch = p0 + 40 a c` | sau 7,0, cao 1,6 → sau 6,7, cao 3,3; 39 mm | Từ một người mở ra cả pha. | Cận mặt. |
| ![down](gif/down.gif) | `down`<br>**Xuống thấp** | `pitch = p0 - 40 a c` | sau 6,7, cao 3,3 → sau 7,0, cao 1,6; 39 mm | Từ bản đồ vào tầm mắt tướng. | Bụi cây che ở tầm thấp. |
| ![orbit](gif/orbit.gif) | `orbit`<br>**Xoay quanh** | `yaw = y0 + 360 a s c` | đủ một vòng cách 6,9, cao 2,5; 39 mm<br>`amount` 1,00 | Tướng làm chủ khung: vừa hạ xong, đang tụ chiêu. | Có đá hay tường sát tướng; cảnh dưới 1,2 giây. Cần từ 1,2 s. |
| ![helix](gif/helix.gif) | `helix`<br>**Xoắn ốc** ★ | `yaw = y0 + 180 a s (1-u); pitch = p0 + 40 a (1-u); d = d0 e^(0.7 a (1-u))` | phải 8,7, cao 6,2 → sau 6,9, cao 2,5; 39 mm | Từ toàn cảnh xoắn xuống một người trước giao tranh. | Giữa pha đông người. Cần từ 1,2 s. |
| ![crane](gif/crane.gif) | `crane`<br>**Cần cẩu** | `pitch = p0 + 35 a (1-u); d = d0 e^(0.5 a (1-u)); flip: ngược thời gian` | sau 8,3, cao 8,6 → sau 6,9, cao 2,5; 39 mm<br>`amount` 0,91 | Hạ xuống: mở cảnh, đáp xuống người cần nhìn. Nâng lên: kết pha. | Tán cây ngay trên đầu. |
| ![pedestal](gif/pedestal.gif) | `pedestal`<br>**Nâng thẳng** | `lift = l0 + 2 a s c` | sau 6,9, cao 1,9 → sau 6,9, cao 3,1; 39 mm<br>`amount` 0,56 | Lộ người sau vật che; tướng đứng dậy. | Nhìn từ trên: gần như không thấy. |
| ![truck](gif/truck.gif) | `truck`<br>**Trượt ngang** | `camera và điểm ngắm cùng dời 0.6 a W s c sang phải` | sau 6,9, trái 0,9, cao 2,5 → sau 6,9, phải 0,9, cao 2,5; 39 mm<br>`amount` 0,46 | Lướt qua hàng quân, vật tiền cảnh quét qua ống kính. | Một tướng đứng yên giữa nền trống. |
| ![pan](gif/pan.gif) | `pan`<br>**Lia ngang** | `camera đứng yên, điểm ngắm dời 0.8 a W s c sang phải` | sau 6,9, cao 2,5; 39 mm<br>`amount` 0,56 | Từ người này sang người kia trong cùng một chỗ. | Tướng đang lao nhanh: dùng chân máy. |
| ![tilt](gif/tilt.gif) | `tilt`<br>**Lia dọc** | `camera đứng yên, điểm ngắm dời 0.45 a W s c lên` | sau 6,8, cao 2,7 → sau 6,9, cao 2,7; 39 mm<br>`amount` 0,72 | Từ chân lên mặt khi giới thiệu tướng. | Nhìn từ trên. |
| ![tripod](gif/tripod.gif) | `tripod`<br>**Chân máy** ★ | `camera đứng ở chỗ của giữa cảnh; yaw, pitch, d tính lại từ chỗ đó tới tướng ở mỗi mốc` | cách 7 m ở giữa cảnh, 39 mm | Tướng lướt qua khung như phim thể thao; thấy rõ lướt nhanh cỡ nào. | Tướng đứng yên: giống hệt đứng yên. |
| ![tracking](gif/tracking.gif) | `tracking`<br>**Bám ngang** | `yaw = 90 s kể từ hướng chạy; pitch = 8; d = d0; điểm ngắm đi trước tướng 0.25 a W` | phải 6,9, cao 2,4; 39 mm | Rượt đuổi, chạy tới giao tranh: tướng đứng yên trong khung, thế giới trôi qua. Chừa chỗ trống phía trước mặt. | Tướng đứng yên: không có gì trôi. |
| ![leading](gif/leading.gif) | `leading`<br>**Dẫn trước** | `yaw = 180 kể từ hướng chạy; pitch = 6; d = d0 e^(-0.5 a c)` | trước 7,0, cao 2,2; 39 mm | Thấy mặt tướng đang lao tới; đồng đội hiện ra sau lưng. | Tướng quay đầu giữa cảnh: thành quay lưng. |
| ![overhead](gif/overhead.gif) | `overhead`<br>**Từ đỉnh đầu** | `pitch = 85; yaw = y0 + 70 a s c; d = max(d0, 9)` | sau 0,7, trái 0,3, cao 10,4 → sau 0,7, phải 0,3, cao 10,4; 39 mm<br>`amount` 0,57 | Vị trí của cả đội như trên bản đồ; vòng chiêu tròn đẹp nhất nhìn từ đây. | Dưới tán cây. |
| ![aerial](gif/aerial.gif) | `aerial`<br>**Bay flycam** | `pitch = max(p0, 32); d = max(d0, 22); camera và điểm ngắm cùng tiến 0.9 a W c` | sau 23,5, cao 13,1 → sau 13,9, cao 13,1; 39 mm | Mở đầu phim, chuyển sang nơi khác trên map. | Đang giao tranh: tướng quá nhỏ. Cần từ 1,2 s. |
| ![pov](gif/pov.gif) | `pov`<br>**Qua mắt tướng** | `camera ở đầu tướng, cao 1.75 m, trước mặt 0.45 m, nhìn theo hướng tướng nhìn; f = 75` | ở mắt tướng, 23 mm | Một, hai giây ngay trước khi ra tay hay bị hạ. | Tướng xoay liên tục: người xem chóng mặt. |
| ![swoop](gif/swoop.gif) | `swoop`<br>**Bổ nhào** | `d = d0 e^(1.5 a (1-u)); pitch = p0 + 45 a (1-u); yaw = y0 + 70 a s (1-u); roll = 18 a s sin(pi u)` | sau 10,4, phải 9,3, cao 11,5 → sau 6,9, cao 2,5; 39 mm<br>`amount` 0,67 | Bay từ trên cao lao thẳng vào pha. | Hơn hai lần mỗi phim. Cần từ 0,8 s. |
| ![dutch](gif/dutch.gif) | `dutch`<br>**Nghiêng máy** | `roll = 25 a s (0.6 + 0.4 u); d = d0 e^(-0.15 c)` | sau 7,5, cao 2,6 → sau 6,4, cao 2,4; 39 mm<br>`amount` 0,60 | Bất an: bị vây, sắp thua. | Nhìn từ trên: không có chân trời nên không thấy nghiêng. |
| ![handheld](gif/handheld.gif) | `handheld`<br>**Cầm tay** | `với q(k) = 0.7 sin(2 pi 0.62 T + 2.1 k) + 0.3 sin(2 pi 1.15 T + k), T giây: ngang 0.028 a W q(0), lên 0.02 a W q(1), roll 1.4 a q(2)` | sau 6,9, cao 2,6 → sau 6,9, phải 0,1, cao 2,5; 39 mm<br>`amount` 0,50 | Hồi hộp, như có người cầm máy đứng trong pha. Nền gần lắc nhiều hơn nền xa, thật hơn rung ở hậu kỳ. | Cùng lúc với drift kiểu hand hay hit_shake của hậu kỳ. |
| ![roll](gif/roll.gif) | `roll`<br>**Lăn máy** | `roll = 360 a s (1-u)` | sau 6,9, cao 2,5; 39 mm<br>`amount` 1,00 | Từ chao đảo về thẳng đúng lúc trúng đòn. | Hai cảnh liền nhau. |
| ![zoom](gif/zoom.gif) | `zoom`<br>**Zoom ống kính** | `tan(f/2) = tan(f0/2) e^(-0.9 a s c)` | sau 6,9, cao 2,5; 28 → 53 mm<br>`amount` 0,71 | Cảm giác quan sát từ xa, phim tài liệu. | Cần chiều sâu: dùng tiến vào. |
| ![crash_zoom](gif/crash_zoom.gif) | `crash_zoom`<br>**Zoom giật** | `tan(f/2) = tan(f0/2) e^(0.9 a) tới 0.18 s trước mốc, rồi về f0 đúng mốc và giữ` | sau 6,9, cao 2,5; 16 → 39 mm<br>`amount` 1,00 | Đúng cú trúng đòn, một chi tiết gây sốc. | Chồng lên punch_cut của hậu kỳ. |
| ![dolly_zoom](gif/dolly_zoom.gif) | `dolly_zoom`<br>**Dolly zoom** | `d = d0 e^(0.9 a s c); tan(f/2) = tan(f0/2) d0 / d` | sau 5,2, cao 2,2 → sau 9,1, cao 2,8; 29 → 51 mm<br>`amount` 0,62 | Nhận ra mình bị phục kích; một lần mỗi phim. | Nhìn từ trên: nền là mặt đất nên gần như không thấy. Cần từ 1,0 s. |
| ![rack_focus](gif/rack_focus.gif) | `rack_focus`<br>**Đổi nét** | `nét ở s1 tới giữa cảnh, 0.45 s chuyển sang s2; N = F^2 abs(1/s1 - 1/s2) / (0.036 * 0.05 a), F = 0.018 / tan(f0/2) m` | sau 6,9, cao 2,5; 39 mm | Chuyển chú ý từ người này sang người kia mà không cắt: kẻ rình phía sau hiện rõ. | Hai người cách máy bằng nhau: không có gì để đổi. Nhìn từ trên cũng vậy. Cần từ 1,2 s. |
| ![time_slice](gif/time_slice.gif) | `time_slice`<br>**Dừng thời gian** | `trận đứng yên ở giây T; yaw = y0 + 180 a s u; hết cảnh, trận chạy tiếp từ T` | sau 6,9, cao 2,5 → phải 6,9, cao 2,5; 39 mm<br>`amount` 0,50 | Đúng cú hạ gục đẹp nhất: mọi thứ đứng lại, máy bay vòng quanh. | Hơn một lần mỗi phim; tường hay đá sát tướng. Cần từ 0,8 s. |

Hình tĩnh năm thời điểm của từng mẫu nằm trong `sheet/<tên>.jpg`.

## Đối chiếu 44 mục của trang gốc

| Nhóm | Mục | Ở đây |
|---|---|---|
| Camera (13) | pan, tilt, roll | `pan`, `tilt`, `roll` |
| | dolly in, dolly out | `in`, `out` |
| | truck, pedestal | `truck`, `pedestal` |
| | crane up, crane down | `crane`, đổi chiều bằng `flip` |
| | arc, 360 orbit | `left`, `right` cho tới 90°; `orbit` cho nửa vòng như hình trên trang gốc (`amount` 0,5) hay đủ 360° (`amount` 1) |
| | tracking, leading | `tracking`, `leading` |
| Ống kính (5) | zoom in, zoom out, crash zoom, dolly zoom | `zoom`, `crash_zoom`, `dolly_zoom` |
| | rack focus | `rack_focus` |
| Kiểu máy (8) | static, dutch | `still`, `dutch` |
| | gimbal | Mặc định: đường đi luôn êm |
| | handheld | `handheld` trong cảnh 3D, hoặc [`drift` kiểu `hand`](../keyframes/README.md) ở hậu kỳ |
| | POV, overhead, aerial flyover | `pov`, `overhead`, `aerial` |
| | FPV | `swoop` |
| Tốc độ (7) | slow motion, speed ramp | [`speed_ramp`](../keyframes/README.md), velocity |
| | freeze frame, reverse | [`freeze`, `rewind`](../keyframes/README.md) |
| | time-slice | `time_slice` |
| | time-lapse, hyperlapse | Bỏ: hai kiểu này nén nhiều phút thành vài giây, còn cảnh 3D của một pha chỉ dài vài giây |
| Chuyển cảnh (11) | cut | Cắt trơn |
| | jump cut | Cắt bỏ một đoạn ngay giữa cảnh, góc máy giữ nguyên. AoV Montage có lệnh `jump` |
| | smash cut | [`smash_cut`](../keyframes/README.md): im hẳn rồi cảnh mới đập vào |
| | whip pan, wipe, cross dissolve, fade to black | [`whip`, `wipe`, `dissolve`, `dip`](../keyframes/README.md) |
| | match cut | Đặt khung hình đầu của cảnh sau bằng khung hình cuối của cảnh trước: cùng `yaw` so với hướng tướng, `pitch`, `distance`, `fov`, `lift`. AoV Montage có lệnh `match` làm việc này |
| | morph | [`morph`](../keyframes/README.md), cho hai hình cùng khung |
| | J-cut, L-cut | Dời chỗ cắt tiếng khỏi chỗ cắt hình: trên trang gốc tiếng vào sớm hoặc ra muộn 0,2 lần độ dài đoạn. AoV Montage có thông số `sound` ở mỗi chỗ cắt, thường 0,3 tới 0,6 s |

## Trang gốc thiếu gì

- **Mốc trúng đòn.** Zoom giật đẹp hay không nằm ở chỗ nó dừng đúng khung hình trúng đòn. `crash_zoom` nhận mốc đó.
- **Chân máy (`tripod`).** Máy đứng một chỗ quay theo người, như quay thể thao. Đây là cách rõ nhất để thấy một cú lướt nhanh cỡ nào.
- **Xoắn ốc (`helix`).** Vừa vòng vừa hạ, từ toàn cảnh về một người.
- **Hợp góc nào.** Nghiêng máy và dolly zoom gần như không thấy được khi nhìn từ trên xuống. `suits` lọc sẵn.
- **Dài bao lâu.** `least` là số giây tối thiểu để mắt kịp đọc.

## Chọn thế nào

1. Chọn góc máy trước, chuyển động sau. Góc sai thì chuyển động nào cũng dở.
2. Phần lớn cảnh nên đứng yên hoặc đi rất nhẹ. Mẫu mạnh (`swoop`, `dolly_zoom`, `roll`) dùng một, hai lần mỗi phim.
3. Đã rung hay zoom ở hậu kỳ thì máy quay nên đi nhẹ, và ngược lại.

## Thêm mẫu

Thêm một mục trong `moves.json`, một dòng trong `way()` của `scripts/camera_moves.py`, rồi chạy `python3 -m unittest tests.test_camera_moves`. Test kiểm giới hạn, khung hình đã chọn có hiện ra đúng chỗ không, và `flip` có tác dụng không.
