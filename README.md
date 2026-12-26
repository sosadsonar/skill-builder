# Skill Builder — Highlight Montage

Bộ tài liệu vận hành cho **Highlight Montage cinematic + gameplay hybrid**. Rulebook đi kèm là profile UE 5.6+ cho Action/Shooter. Harness và checklist dùng theo mục đích phiên, với UE5, Blender, Unity, Godot hoặc công cụ khác do người dùng chọn.

| File | Vai trò |
|---|---|
| [SKILL.md](SKILL.md) và [tool_requirements.json](tool_requirements.json) | Điểm vào cho agent và manifest năng lực harness. |
| [HIGHLIGHT_MONTAGE_RULEBOOK.md](HIGHLIGHT_MONTAGE_RULEBOOK.md) | SOP, Source Registry, Camera Matrix, EMR và Appendix Pass 4. |
| [rulebook.json](rulebook.json) | Policy máy đọc được, gồm profile, thresholds, rules và `qa_gates` của năm Agent. |
| [templates/shot_checklist.template.md](templates/shot_checklist.template.md) | Checklist trống cho mọi rule, EMR, occlusion auto check, quyết định trade-off và gate tổng hợp. |
| [schemas/shot_state.schema.json](schemas/shot_state.schema.json) và [state/_example/shot_01.json](state/_example/shot_01.json) | Định dạng và dữ liệu mẫu cho state của shot/montage. |
| [schemas/harness_lock.schema.json](schemas/harness_lock.schema.json) | Cấu trúc lựa chọn công cụ và phạm vi checklist theo phiên. |
| [scripts/reset_state.py](scripts/reset_state.py) | Khởi tạo, reset có archive và đồng bộ bản Markdown. Dùng Python 3.9+ trên Linux/POSIX, chỉ cần thư viện chuẩn. |
| [camera-movements/README.md](camera-movements/README.md) và [scripts/camera_moves.py](scripts/camera_moves.py) | 29 chuyển động máy quay viết thành công thức, có GIF, chỗ đặt máy nhìn từ trên và từ bên, hợp góc nào, cần bao lâu. |
| [keyframes/README.md](keyframes/README.md), [scripts/keyframes.py](scripts/keyframes.py) và [scripts/keyframe_render.py](scripts/keyframe_render.py) | Sinh keyframe cho chuyển cảnh và cú đánh theo mốc, phong cách và seed. Có GIF mẫu cho từng kỹ thuật và bảng phần dư đã đo. |
| [scripts/bootstrap.py](scripts/bootstrap.py) và [tests/test_checklist.py](tests/test_checklist.py) | Kiểm tra gói, chạy thử checklist trong thư mục tạm và hỗ trợ cài bản sao cục bộ. |

## Dùng gói chia sẻ

Giải nén ZIP và chạy `python3 scripts/bootstrap.py` trong thư mục `skill-builder/`. Lệnh kiểm tra cây thư mục, đọc các file JSON và chạy bộ test gồm tạo shot nháp, đồng bộ proof, reset và đối chiếu archive. Nếu môi trường đã có `jsonschema`, script kiểm thêm hai schema. Khi thiếu thư viện này, script báo rõ bước bỏ qua.

Để cài bản sao vào một thư mục mới, dùng `python3 scripts/bootstrap.py --install-to ../my-skills/skill-builder`. Đích được tính từ thư mục đang đứng. Script kiểm tra chính gói chứa nó, chỉ sao chép các file phân phối và state mẫu, rồi dừng nếu đích đã tồn tại. Việc tải phần mềm bên ngoài vẫn cần yêu cầu rõ ràng theo phiên.

## Tooling & Execution Contract (Portable / Relative Paths)

`RULEBOOK_ROOT` là thư mục chứa `README.md` và `rulebook.json`. Mặc định là thư mục cha của `scripts/` chứa script, tức `.` khi đứng tại thư mục gốc. Biến môi trường `RULEBOOK_ROOT` ghi đè mặc định. Nếu giá trị biến là đường dẫn tương đối, script resolve từ thư mục làm việc hiện tại.

| Vai trò | Đường dẫn tính từ `RULEBOOK_ROOT` |
|---|---|
| Chỉ đọc khi chạy checklist hoặc reset | `./HIGHLIGHT_MONTAGE_RULEBOOK.md`, `./rulebook.json`, `./templates/shot_checklist.template.md`, `./schemas/shot_state.schema.json` |
| State và bản hiển thị | `./state/<montage_id>/<shot_id>.json`, `./state/<montage_id>/<shot_id>.md`. Dùng `_montage` cho checklist cấp montage. |
| Lock harness | `./state/_harness/harness.lock.json`. Thư mục `_harness` dành riêng cho harness, kể cả khi chọn đích archive tùy chỉnh. |
| Bản lưu trước reset | `./archive/` mặc định. Đường dẫn `--archive-dir` tương đối được resolve từ `RULEBOOK_ROOT`. |
| Script | `./scripts/reset_state.py` |

Kiểm tra cú pháp JSON tại `RULEBOOK_ROOT` bằng lệnh sau.

```bash
python3 -c "import json; json.load(open('rulebook.json')); json.load(open('state/_example/shot_01.json'))"
```

## Harness Tool Discovery & Acquisition Protocol (Portable)

Người dùng quyết định mục đích, engine/DCC và công cụ cho từng phiên. [tool_requirements.json](tool_requirements.json) là danh mục năng lực. Chọn slot theo phiên từ các mục điều phối, kiểm state/proof, kiểm media, tự động hóa engine/DCC và xác minh nguồn. Ví dụ, phiên chỉ kiểm proof có thể dùng validator sẵn có. Phiên render có thể cần bridge cho Blender, Unity, Godot hoặc UE5 tùy dự án.

1. **Chốt phạm vi phiên.** Dùng engine/DCC và tool người dùng đã chỉ định. Khi một quyết định còn thiếu và ảnh hưởng tới kết quả, đưa lựa chọn để người dùng chốt. Với engine/DCC khác UE5, dùng tiêu chí chung phù hợp và policy của dự án. Ghi lại những gate đặc thù UE5 cần tiêu chí tương ứng của dự án.
2. **Đánh giá khi cần.** Ưu tiên tool đã có trong phạm vi phiên. Khi cần đề xuất thêm, đối chiếu tài liệu chính thức, changelog, benchmark hoặc báo cáo triển khai độc lập. Kiểm license, OS, kiến trúc, phiên bản engine/DCC, mức truy cập mạng, telemetry, sandbox và khả năng pin phiên bản. Nêu ứng viên, lý do và giới hạn bằng chứng để người dùng quyết định.
3. **Tải hoặc cài theo yêu cầu rõ ràng.** Chỉ tải, cài hay cập nhật engine, CLI, thư viện, add-on, MCP hoặc plugin khi người dùng yêu cầu thao tác đó cho phiên và môi trường cho phép. Quy tắc này áp dụng cả trong sandbox/venv. Việc người dùng chọn engine hay yêu cầu đề xuất tool chỉ xác định phạm vi làm việc. Khi được yêu cầu cài, kiểm nguồn phát hành, pin phiên bản và xác minh digest hoặc chữ ký khi có. Giữ hai file rulebook và script reset ở chế độ chỉ đọc trong lúc dựng harness.
4. **Smoke-test và ghi lock.** Kiểm các slot đã chọn bằng dữ liệu nháp. Khi phiên có checklist QA, validate state và thử reset trên một bản sao tạm. Ghi `manifest_version` và lưu mục theo ID phiên trong `sessions` của `state/_harness/harness.lock.json`, gồm mục đích, ngày đánh giá, OS/kiến trúc, engine/DCC và phiên bản nếu áp dụng. Với mỗi slot đã kiểm, ghi tool và phiên bản, nguồn đánh giá, lý do chọn, kết quả test và lệnh cài nếu có.
5. **Tái sử dụng theo lựa chọn của người dùng.** Dùng lại mục lock tương thích với mục đích, engine/DCC và tool của phiên. Giữ các mục của phiên khác khi cập nhật lock. Khi thiếu tool cho năng lực thực sự cần và người dùng chưa yêu cầu tải, báo lựa chọn cho họ và ghi `status: "blocked"` cùng lý do nếu ghi lock. Tiếp tục phần việc thực hiện được với tool hiện có.

### Mẫu yêu cầu khởi tạo

> Đọc `SKILL.md`, `README.md` và `tool_requirements.json` tại `RULEBOOK_ROOT`. Mục đích phiên này là [mục đích]. Tôi chọn [engine/DCC hoặc không cần engine] và muốn dùng [công cụ]. Kiểm tra công cụ sẵn có, đề xuất lựa chọn cho các năng lực còn thiếu và tiếp tục phần việc làm được. Chỉ tải hoặc cài thêm khi tôi yêu cầu rõ. Ghi kết quả kiểm thử và lựa chọn của phiên vào `./state/_harness/harness.lock.json`.

### Chọn phạm vi theo phiên

Khi chỉ cần kiểm một phần, agent ghi vào `sessions` của lock theo [schema](schemas/harness_lock.schema.json). Ví dụ sau dành cho phiên duyệt animation Blender thủ công. `slots` rỗng vì phiên này dùng playblast có sẵn. Dùng ID riêng cho mỗi phiên và giữ các mục khác trong lock.

```json
{
  "manifest_version": 2,
  "sessions": {
    "pose_review": {
      "purpose": "Duyệt tiếp xúc chân và tay trong playblast",
      "engine_or_dcc": "Blender",
      "checklist_ids": ["AN-01", "AN-02"],
      "slots": {}
    }
  }
}
```

```bash
python3 scripts/reset_state.py --montage teaser_01 --shot pose_take --from-template --session pose_review
python3 scripts/reset_state.py --montage teaser_01 --shot pose_take --sync-checklist
```

Với Unity, Godot hoặc dự án khác, chọn ID phù hợp với brief. Phiên chỉ kiểm file có thể đặt `engine_or_dcc` thành `null`. Phạm vi rút gọn chỉ xác nhận các mục được chọn. Nếu thêm gate tổng hợp, đưa cả các mục `must_pass` áp dụng vào `checklist_ids`. Khi bỏ trường này, script dùng cả danh mục.

Mỗi slot đã kiểm ghi `status` là `locked`, kèm `tool`, `version` và `proof_items` liệt kê từng ID dùng kết quả của tool. Khi slot bị chặn, ghi `blocked`, `reason` và các ID phụ thuộc. Trong phiên đã liên kết, script kiểm các ID khai báo ở `proof_items` khi đồng bộ. Critic kiểm tính đầy đủ của khai báo và nội dung bằng chứng.

## Khởi tạo checklist đầy đủ

Dùng các lệnh sau cho ID mới. **Với ID đã có, `--from-template` sẽ lưu bản cũ rồi reset.** Dùng `--sync-checklist` để cập nhật bản hiển thị sau khi duyệt.

```bash
python3 scripts/reset_state.py --montage teaser_01 --shot shot_01 --from-template
python3 scripts/reset_state.py --montage teaser_01 --shot _montage --from-template
```

Dùng `state/teaser_01/shot_01.json` cho các kiểm tra của shot và `state/teaser_01/_montage.json` cho các kiểm tra tổng thể như beat sheet, cut list, bản giao và duyệt cuối. Cả hai dùng cùng danh mục. Với mục có điều kiện hoặc nằm ở cấp khác, ghi lý do trong `note` và đính kèm proof về phạm vi áp dụng đã được Critic duyệt. Có thể trỏ đến báo cáo tổng hợp ở cấp tương ứng nếu báo cáo chỉ rõ kết quả cho mục đó.

Profile mặc định bật SDR. Phiên có thể ghi đè các cờ bằng `"delivery": {"sdr": true, "hdr": false, "vertical_9_16": true}`. Khi duyệt gate tổng hợp, script bỏ qua điều kiện đầu ra đã tắt của CD-02, CD-03 và CD-04. Ô tương ứng có thể để trống. Lưu reference, spec safe-zone và giá trị hiệu chuẩn đã đo vào manifest dự án. Giữ mục cần benchmark ở `blocked` đến khi có số đo đúng build, preset và hardware đích.

## Quy trình Anti-Fake-Tick

1. Agent đọc điều kiện của rule và gate trong `rulebook.json`. Ghi `proof_uri` là đường dẫn tương đối từ `RULEBOOK_ROOT` đến file ảnh, video, log hoặc JSON có sẵn. Sau khi resolve đường dẫn và symlink, file proof phải nằm trong `RULEBOOK_ROOT`. Proof cần chỉ rõ ID mục, shot/montage, build và frame/timecode khi phù hợp. Thiếu proof thì đặt `blocked`. Proof cho thấy tiêu chí chưa đạt thì đặt `fail`.
2. Agent chỉ chuyển `todo` sang `pass` sau khi QA xác nhận mục đạt và Critic đối chiếu proof với tiêu chí. Ghi `verified_by` dạng `editor_critic_agent:<reviewer-id>`, `checked_at` dạng ISO 8601 có múi giờ và kết quả tóm tắt trong `note`. Nếu dùng tool do harness khám phá để tạo hoặc kiểm proof, bắt buộc ghi phiên bản đã chạy trong `note` theo dạng `tool_version: <slot>=<tool>@<version>` cho mỗi tool đã dùng. Critic đối chiếu thông tin này với lock trước khi duyệt. Sau khi sửa mục fail/blocked, đưa về `todo` để QA lại. Duyệt lại nếu đổi take, profile hoặc proof.
3. Critic loại nguồn có `verification_status.numeric_evidence_allowed = false` khỏi tập bằng chứng số. Giữ nhãn `[U]` cho nội dung chưa xác minh. Các giá trị `[H]` cần log/playblast/benchmark theo tiêu chí.
4. Khi đồng bộ, script kiểm file, reviewer, thời điểm và từng dòng `tool_version` theo liên kết trong lock. Script ghi `proof_sha256` lần đầu mục pass hợp lệ. Nếu đã có hash do QA cung cấp, script đối chiếu ngay. Khi nội dung thay đổi, cần duyệt lại. Với state cũ chưa có hash, Critic cần đối chiếu bản hiện tại trước lần đồng bộ đầu tiên.
5. Mục pass thiếu điều kiện chuyển sang `blocked`. Script kiểm gate tổng hợp sau khi kiểm từng mục con. Một gate còn thiếu mục bắt buộc sẽ để ô trống. Khi đồng bộ báo lỗi về ID, owner hoặc lock, sửa nguồn dữ liệu rồi chạy lại trước khi dùng bản Markdown.

```bash
python3 scripts/reset_state.py --montage teaser_01 --shot shot_01 --sync-checklist
```

JSON là state chính. Bản Markdown chỉ hiển thị `[x]` cho pass đủ proof và thông tin duyệt. Với profile UE5, áp dụng occlusion sweep cho FP/TP, khóa seed PCG, rebuild HLOD và chạy EMR trước lighting polish và trước final. Chỉ chạy final MRQ khi các gate blocking áp dụng đã được duyệt.

## Reset và lưu bản cũ

```bash
python3 scripts/reset_state.py --montage teaser_01 --shot shot_01
python3 scripts/reset_state.py --montage teaser_01 --shot _montage --from-template --archive-dir archive
```

Mỗi lần reset state có sẵn, script copy JSON và bản Markdown nếu có vào một thư mục riêng trong `archive/` hoặc trong `--archive-dir`. Sau đó script đưa các mục về `todo`, xóa trường proof, reviewer và timestamp bằng `null`, giữ `note`, tăng `reset_count` và ghi lại Markdown. Các file proof vẫn ở vị trí đã lưu.

Reset thường giữ danh mục, phiên và phiên bản trong state, đồng thời xóa hash proof. Thêm `--from-template` để lấy danh mục và phiên bản rulebook hiện tại, giữ ghi chú theo ID còn tồn tại. Có thể chọn phiên khác bằng `--session` khi dựng lại từ template. Lần khởi tạo bắt đầu ở `reset_count: 0`. Nếu tiến trình bị ngắt sau khi JSON cập nhật, chạy `--sync-checklist` để tạo lại Markdown.

## Kiểm thử

Chạy `python3 -B -m unittest discover -s tests -v` tại thư mục gốc để kiểm tra gate, proof, phạm vi phiên và reset trên dữ liệu tạm. Các bài kiểm thử dùng lock giả lập và thư viện chuẩn Python. Kiểm tra bản render, log engine và benchmark cần dữ liệu thật của dự án.
