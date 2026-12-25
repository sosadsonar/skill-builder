# Chuyển động máy

21 chuyển động máy quay ảo viết thành công thức. Bạn chọn một khung hình (đứng đâu, nhìn từ góc nào), tool trả về đường đi của máy từ khung hình đó. Mỗi công thức chỉ có một núm `amount` từ 0 tới 1 và một nút đổi chiều `flip`.

Danh sách bắt đầu từ trang [camera movements của Morphic](https://morphic.com/resources/shots/camera-movements). Trang đó gọi tên và mô tả 44 mục cho AI làm video, không có con số nào. Công thức ở đây là của tool này, đã thử trên trận MOBA dựng lại bằng 3D.

## Dùng nhanh

```bash
python3 scripts/camera_moves.py list                                  # tên, công thức, khi nào dùng
python3 scripts/camera_moves.py suits side --long 1.5                 # mẫu hợp với góc ngang trong 1,5 giây
python3 scripts/camera_moves.py make dolly_zoom --pose yaw=20,pitch=9,distance=7,fov=50,lift=1.5 --long 2 --flip
```

`make` trả về các mốc `w` từ 0 tới 1, mỗi mốc có đủ `yaw`, `pitch`, `distance`, `fov`, `lift`, `roll`, `side`, `ahead`. Đi giữa các mốc bằng đường cong đơn điệu bậc ba trên thời gian đã làm êm, chỉ dừng ở hai đầu; hàm `at()` trong script là bản mẫu để chép sang phần mềm khác.

Hai chỗ lấy từ dữ liệu trận, đừng đoán: `--hit` là lúc trúng đòn (cho `crash_zoom`), và đường đi của tướng (cho `tripod`, chỉ gọi được từ Python qua `subject`).

## Ký hiệu

- `a` là `amount`. `t` là thời gian 0 tới 1, `u = t²(3 − 2t)`, `c = u − 1/2`. `s` là 1, đổi chiều thì là −1.
- `y0 p0 d0 f0 l0`: góc xoay, độ cao, khoảng cách, FOV ngang và độ cao điểm ngắm của khung hình đã chọn.
- `W = 2 d0 tan(f0/2)`: bề ngang của cảnh tại chỗ tướng đứng, tính bằng mét. Nhờ nó, lia và trượt nhìn như nhau dù máy gần hay xa.
- Khoảng cách và ống kính đi theo cấp số nhân, để nửa đầu và nửa sau trông nhanh như nhau.
- `keeps` trong [moves.json](moves.json) cho biết khung hình đã chọn hiện ra ở giữa cảnh hay cuối cảnh.

## Các mẫu

★ là phần thêm so với trang gốc.

| Xem | Tên | Công thức | Hợp khi | Tránh khi |
|---|---|---|---|---|
| ![still](gif/still.gif) | `still`<br>**Đứng yên** | `y0 p0 d0 f0` | Để hành động tự kể: đấu tay đôi nhìn từ trên, khoảng lặng. | Cảnh dài hơn 4 giây mà trong khung không có gì đổi. |
| ![in](gif/in.gif) | `in`<br>**Tiến vào** | `d = d0 e^(-a c)` | Dồn căng trước cú hạ. | Máy đã sát nhân vật. |
| ![out](gif/out.gif) | `out`<br>**Lùi ra** | `d = d0 e^(a c)` | Cho thấy còn lại một mình; kết phim. | Ngay lúc trúng đòn. |
| ![left](gif/left.gif) | `left`<br>**Vòng trái** | `yaw = y0 - 90 a c` | Lộ mặt khác của tướng, nền trôi phía sau. | Nhìn từ trên: cả map xoay, mất phương hướng. |
| ![right](gif/right.gif) | `right`<br>**Vòng phải** | `yaw = y0 + 90 a c` | Như vòng trái. | Vượt qua đường nối hai tướng: hai bên đổi chỗ. |
| ![up](gif/up.gif) | `up`<br>**Lên cao** | `pitch = p0 + 40 a c` | Từ một người mở ra cả pha. | Cận mặt. |
| ![down](gif/down.gif) | `down`<br>**Xuống thấp** | `pitch = p0 - 40 a c` | Từ bản đồ vào tầm mắt tướng. | Bụi cây che ở tầm thấp. |
| ![orbit](gif/orbit.gif) | `orbit`<br>**Xoay quanh** | `yaw = y0 + 360 a s c` | Tướng làm chủ khung: vừa hạ xong, đang tụ chiêu. | Có đá hay tường sát tướng; cảnh dưới 1,2 giây. Cần từ 1,2 s. |
| ![helix](gif/helix.gif) | `helix`<br>**Xoắn ốc** ★ | `yaw = y0 + 180 a s (1-u); pitch = p0 + 40 a (1-u); d = d0 e^(0.7 a (1-u))` | Từ toàn cảnh xoắn xuống một người trước giao tranh. | Giữa pha đông người. Cần từ 1,2 s. |
| ![crane](gif/crane.gif) | `crane`<br>**Cần cẩu** | `pitch = p0 + 35 a (1-u); d = d0 e^(0.5 a (1-u)); flip: ngược thời gian` | Hạ xuống: mở cảnh, đáp xuống người cần nhìn. Nâng lên: kết pha. | Tán cây ngay trên đầu. |
| ![pedestal](gif/pedestal.gif) | `pedestal`<br>**Nâng thẳng** | `lift = l0 + 2 a s c` | Lộ người sau vật che; tướng đứng dậy. | Nhìn từ trên: gần như không thấy. |
| ![truck](gif/truck.gif) | `truck`<br>**Trượt ngang** | `camera và điểm ngắm cùng dời 0.6 a W s c sang phải` | Lướt qua hàng quân, vật tiền cảnh quét qua ống kính. | Một tướng đứng yên giữa nền trống. |
| ![pan](gif/pan.gif) | `pan`<br>**Lia ngang** | `camera đứng yên, điểm ngắm dời 0.8 a W s c sang phải` | Từ người này sang người kia trong cùng một chỗ. | Tướng đang lao nhanh: dùng chân máy. |
| ![tilt](gif/tilt.gif) | `tilt`<br>**Lia dọc** | `camera đứng yên, điểm ngắm dời 0.45 a W s c lên` | Từ chân lên mặt khi giới thiệu tướng. | Nhìn từ trên. |
| ![tripod](gif/tripod.gif) | `tripod`<br>**Chân máy** ★ | `camera đứng ở chỗ của giữa cảnh; yaw, pitch, d tính lại từ chỗ đó tới tướng ở mỗi mốc` | Tướng lướt qua khung như phim thể thao; thấy rõ lướt nhanh cỡ nào. | Tướng đứng yên: giống hệt đứng yên. |
| ![swoop](gif/swoop.gif) | `swoop`<br>**Bổ nhào** | `d = d0 e^(1.5 a (1-u)); pitch = p0 + 45 a (1-u); yaw = y0 + 70 a s (1-u); roll = 18 a s sin(pi u)` | Bay từ trên cao lao thẳng vào pha. | Hơn hai lần mỗi phim. Cần từ 0,8 s. |
| ![dutch](gif/dutch.gif) | `dutch`<br>**Nghiêng máy** | `roll = 25 a s (0.6 + 0.4 u); d = d0 e^(-0.15 c)` | Bất an: bị vây, sắp thua. | Nhìn từ trên: không có chân trời nên không thấy nghiêng. |
| ![roll](gif/roll.gif) | `roll`<br>**Lăn máy** | `roll = 180 a s (1-u)` | Từ chao đảo về thẳng đúng lúc trúng đòn. | Hai cảnh liền nhau. |
| ![zoom](gif/zoom.gif) | `zoom`<br>**Zoom ống kính** | `tan(f/2) = tan(f0/2) e^(-0.9 a s c)` | Cảm giác quan sát từ xa, phim tài liệu. | Cần chiều sâu: dùng tiến vào. |
| ![crash_zoom](gif/crash_zoom.gif) | `crash_zoom`<br>**Zoom giật** | `tan(f/2) = tan(f0/2) e^(0.9 a) tới 0.18 s trước mốc, rồi về f0 đúng mốc và giữ` | Đúng cú trúng đòn, một chi tiết gây sốc. | Chồng lên punch_cut của hậu kỳ. |
| ![dolly_zoom](gif/dolly_zoom.gif) | `dolly_zoom`<br>**Dolly zoom** | `d = d0 e^(0.9 a s c); tan(f/2) = tan(f0/2) d0 / d` | Nhận ra mình bị phục kích; một lần mỗi phim. | Nhìn từ trên: nền là mặt đất nên gần như không thấy. Cần từ 1,0 s. |

Hình tĩnh năm thời điểm của từng mẫu nằm trong `sheet/<tên>.jpg`.

## Đối chiếu 44 mục của trang gốc

| Nhóm | Mục | Ở đây |
|---|---|---|
| Camera (13) | pan, tilt, roll | `pan`, `tilt`, `roll` |
| | dolly in, dolly out | `in`, `out` |
| | truck, pedestal | `truck`, `pedestal` |
| | crane up, crane down | `crane`, đổi chiều bằng `flip` |
| | arc, 360 orbit | `left`, `right`, `orbit` (`amount` 1 là đủ 360°) |
| | tracking | Có sẵn: điểm ngắm luôn bám theo tướng |
| | leading | Đặt góc trước mặt; mọi mẫu chạy được từ góc đó |
| Ống kính (5) | zoom in, zoom out, crash zoom, dolly zoom | `zoom`, `crash_zoom`, `dolly_zoom` |
| | rack focus | Chưa có. Cần độ sâu trường ảnh lúc render, bản xem nhanh không cho thấy được |
| Kiểu máy (8) | static, dutch | `still`, `dutch` |
| | gimbal | Mặc định: đường đi luôn êm |
| | handheld | Hậu kỳ, [`drift` kiểu `hand`](../keyframes/README.md) |
| | POV, overhead, aerial flyover | Là góc máy, không phải chuyển động; kết hợp với `out`, `truck` |
| | FPV | `swoop` |
| Tốc độ (7) | slow motion, speed ramp | [`speed_ramp`](../keyframes/README.md), velocity |
| | freeze frame, reverse | [`freeze`, `rewind`](../keyframes/README.md) |
| | time-slice | Chưa có. Phải dừng trận lúc render rồi cho máy bay quanh |
| | time-lapse, hyperlapse | Bỏ: một pha giao tranh dài vài giây, không có gì để tua |
| Chuyển cảnh (11) | cut, jump cut, smash cut | Cắt trơn; jump cut là cắt lại cùng góc, smash cut là cắt từ lặng sang ồn |
| | whip pan, wipe, cross dissolve, fade to black | [`whip`, `wipe`, `dissolve`, `dip`](../keyframes/README.md) |
| | match cut | Chưa tự động: cần chọn hai cảnh có hình khớp nhau |
| | morph | Bỏ: giữa hai cảnh 3D thật nó méo hình |
| | J-cut, L-cut | Chưa có. Cần tiếng của mỗi cảnh lệch khỏi hình |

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
