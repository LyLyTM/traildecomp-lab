# traildecomp-lab

Phòng thí nghiệm chính xác quy mô nhỏ cho **phân rã thành trail của
tournament và đồ thị đầy đủ đa cạnh (complete multigraph)**: một đồ
thị là *universally decomposable* nếu tập cạnh của nó phân rã được
thành các trail với **mọi** bộ độ dài cho phép. Tái dựng tường minh
từ abstract của [arXiv:2612.36766](https://arxiv.org/abs/2612.36766)
(*On the decomposability into trails of tournaments and complete
multigraphs*, Angel Beshirov, Ivan Damnjanović, Žarko Ranđelović,
Joshua Shaw, Quanyu Tang, nộp 22/12/2026).

> Chỉ đọc abstract: chứng minh đơn giản hơn cho đồ thị đầy đủ/đa đồ
> thị đầy đủ, tồn tại tournament universally decomposable mọi cấp,
> tournament near-regular cấp chẵn `n ≥ 16` không universally
> decomposable, mọi near-regular cấp `≤ 11` đều universally
> decomposable, và tính tối thiểu duy nhất của tournament transitive
> của tác giả **không** được tái lập ở đây. Lab tự dựng lại đối
> tượng, census chính xác tournament `n ≤ 5`, mẫu `n = 6–7` và lưới
> `λK_n` tới 21 cạnh.

## Mô hình

- *Trail*: dãy cung/cạnh phân biệt, liên tiếp chung đỉnh (có hướng:
  đầu cung trước là đuôi cung sau); đỉnh được lặp.
- *Bộ độ dài khả thi* (feasible multiset): đa tập độ dài dương cộng
  lại bằng số cung/cạnh mà tập cung/cạnh phân rã được thành trail
  đúng các độ dài đó.
- Không hướng, theo đúng abstract: `G` liên thông là universally
  decomposable nếu mọi phân hoạch của `m(G)` thành `k` phần với
  `k ≥ o(G)/2` (`o` = số đỉnh bậc lẻ) đều khả thi.
- Có hướng, abstract không nêu định nghĩa nên lab định nghĩa tường
  minh: `k ≥ max(1, P)` với `P = Σ max(out(v) − in(v), 0)`. Đây là
  số trail tối thiểu của mọi phân rã (mỗi trail đóng góp một điểm
  bắt đầu nhiều hơn điểm kết thúc tại đỉnh đầu), tức bản sao chính
  xác của `o(G)/2`. Số bộ độ dài khả thi thô không cần định nghĩa
  này và được báo cáo song song.

## Cách tính chính xác

- Mặt nạ trail sinh bằng DFS trên trạng thái `(mặt nạ, đỉnh cuối)`;
  đối chiếu độc lập với điều kiện Euler (liên thông yếu + imbalance
  `0` hoặc `+1/−1`; không hướng: 0 hoặc 2 đỉnh bậc lẻ) trong test.
- Kiểm tra một phân hoạch độ dài bằng backtracking bóc trail chứa
  cung thấp nhất còn lại, memo trạng thái thất bại `(mặt nạ, độ dài
  còn lại)` — chứng minh không khả thi là chính xác, kèm chứng nhân
  phân rã khi khả thi. (DP trên mọi mặt nạ con ban đầu chậm hơn bậc
  độ lớn từ ~18 cung trở lên nên đã thay.)
- Oracle vét cạn độc lập cho test: phân hoạch tập hợp × hoán vị
  trong từng khối.
- Census toàn bộ tournament có nhãn `n ≤ 5` (1.024 tournament tại
  `n = 5`); mẫu ngẫu nhiên có seed `n = 6–7`; near-regular lấy mẫu
  bằng đảo chu trình 3 có hướng (bảo toàn outdegree) từ circulant —
  là mẫu, không phải rút đều. Thư viện chuẩn thuần.

## Phát hiện chính (benchmark 8 bảng, ~39 giây)

- **Census: mọi tournament `n = 3, 4` đều universally decomposable
  (8/8, 64/64), nhưng `n = 5` chỉ 584/1.024 (57,0%)**. Số bộ độ dài
  khả thi trung bình 28,05/42 phân hoạch; regular đạt đủ 42,
  transitive chỉ 11.
- **Transitive tối thiểu duy nhất, khớp khẳng định abstract ở quy
  mô census**: tại `n = 3, 4, 5` các tournament đạt số bộ khả thi
  nhỏ nhất đúng là `n!` tournament transitive có nhãn (6, 24, 120),
  không tournament nào khác chạm sàn. Nhưng transitive vẫn
  universally decomposable tại `n = 4` (sàn `k ≥ 4` loại gần hết
  phân hoạch khó) và chỉ vỡ từ `n = 5`, thiếu đúng `(5,1,1,1,1,1)`
  vì trail trong tournament transitive tăng nghiêm ngặt nên dài tối
  đa `n − 1 = 4`. Thiếu hụt lớn dần: `n = 6` thiếu 5/30, `n = 7`
  thiếu 22/97 phân hoạch cho phép.
- **Dãy điểm (score sequence) gần như quyết định tất cả**: census
  `n = 5`, 8/9 dãy điểm có số bộ khả thi không đổi trên mọi
  tournament cùng dãy; ngoại lệ duy nhất `(1,2,2,2,3)` dao động
  40–41 (240/280 universally decomposable, 40 thiếu đúng `(9,1)`).
  Mẫu 300 tournament ngẫu nhiên `n = 6`: 14/21 dãy điểm có số phân
  hoạch thiếu không đổi, độ rộng tối đa trong cùng dãy là 2.
- **Cản trở imbalance là cơ chế chịu lực, kiểm chứng tuyệt đối**:
  với dãy điểm `(1,2,2,2,3)` tại `n = 5`, phân hoạch `(9,1)` khả thi
  **khi và chỉ khi** có cung từ đỉnh outdegree 3 tới đỉnh outdegree
  1 — đúng 280/280 tournament, không ngoại lệ. Lý do: bỏ một cung
  `u→v` khỏi tập cung, phần còn lại phải là một trail Euler nên
  imbalance ép `u` là đỉnh thừa ra và `v` là đỉnh thiếu vào.
- **Phân hoạch thiếu tập trung ở biên `k = k_min`**: trong 300 mẫu
  `n = 6` (194/300 = 64,7% universally decomposable), 142/158 lượt
  thiếu (89,9%) có đúng `k = k_min`, nơi số trail bắt đầu/kết thúc
  tại mỗi đỉnh bị ép cứng bởi imbalance. Dạng thiếu hay gặp nhất là
  một trail dài cộng toàn singleton — `(9,1⁶)` 42 lần, `(8,1⁷)` 23,
  `(7,1⁸)` 20 — nhưng cũng có dạng cân bằng `(3,3,3,3,3)` thiếu 20
  lần, nên không phải mọi cản trở đều là "một trail quá dài".
- **Near-regular/regular luôn universally decomposable trong mẫu**:
  circulant `n = 5, 6, 7` đạt đủ 42/168/792 phân hoạch cho phép;
  mẫu near-regular `n = 6` 30/30 và regular `n = 7` 10/10 — nhất
  quán với khẳng định abstract (mọi near-regular cấp `≤ 11`), ở quy
  mô lab chạm được. Ngẫu nhiên `n = 7` thì không: 4 mẫu seed cố định
  thiếu 1, 1, 68, 9 phân hoạch, mẫu thiếu 68 có dãy điểm lệch mạnh
  `(1,1,3,3,3,5,5)`.
- **Đồ thị đầy đủ đa cạnh: universally decomposable toàn bộ lưới
  kiểm tra** — `λK₃` với `λ = 1..4`, `λK₄` với `λ = 1..3`, `K₅`,
  `2K₅`, `K₆`, `K₇` (tới 21 cạnh, đủ 792 phân hoạch cho phép tại
  `K₇`), khớp khẳng định abstract cho complete multigraph hệ số
  nhân cố định.

## Chạy

```bash
python3 -m unittest discover -s tests   # 19 test
python3 -m benchmarks.bench             # 8 bảng, ~39 giây
```

## English summary

Exact small-scale lab for trail decompositions of tournaments and
complete multigraphs, reconstructed from the abstract of
arXiv:2612.36766. Feasible length multisets are computed exactly by
backtracking over trail masks (memoised failures, witnesses on
success), cross-checked against Eulerian trail conditions and a
set-partition oracle. Census: all tournaments of order 3–4 are
universally decomposable under the lab's explicit directed analogue
`k >= max(1, P)`, only 584/1024 at order 5; the transitive
tournament is the unique minimiser of the feasible-multiset count
at every census order, matching the abstract's claim at this scale.
Score sequences almost determine the feasible count, and the
imbalance obstruction is exact: at score sequence (1,2,2,2,3) the
partition (9,1) is feasible iff the max-outdegree vertex beats the
min-outdegree vertex (280/280). Missing partitions concentrate at
the boundary `k = k_min` (89.9% in 300 random order-6 samples);
near-regular samples at orders 6–7 and every complete multigraph
tested (up to 21 edges) are universally decomposable.

## Giấy phép

MIT.
