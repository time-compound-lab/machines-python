# ============================================================
# 第1章　足し算を分解する
# ============================================================

# machines.py ― この本のコードは、このファイルに書き足していく

def nor(*inputs):
    """どれか 1 つでも来ていれば 0、何も来ていなければ 1"""
    return 0 if any(inputs) else 1


for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
    print(a, b, "->", nor(a, b))


# 使うもの：1.3 節の nor

def full_adder(nor, a, b, c):
    """上 a、下 b、右から c → (書く, 左へ送る)"""
    n1 = nor(a, b)
    n2 = nor(a, n1)
    n3 = nor(b, n1)
    n4 = nor(n2, n3)       # a と b が同じなら 1
    n5 = nor(n4, c)
    n6 = nor(n4, n5)
    n7 = nor(c, n5)
    write = nor(n6, n7)
    carry = nor(n1, n5)
    return write, carry


# 使うもの：すぐ上の full_adder

for a in (0, 1):
    for b in (0, 1):
        for c in (0, 1):
            w, up = full_adder(nor, a, b, c)
            print(a, b, c, "->", w, up)


# 使うもの：1.4 節の full_adder

def to_bits(n, size=4):
    """5 → [1, 0, 1, 0]。右の桁（1 の位）から順に並べる"""
    return [(n >> i) & 1 for i in range(size)]


def add(nor, xs, ys, c):
    """右の桁から順に足す。(書いた数字の列, 送った数字の列)"""
    writes, carries = [], []
    for a, b in zip(xs, ys):
        w, c = full_adder(nor, a, b, c)
        writes.append(w)
        carries.append(c)
    return writes, carries


def show(bits):
    """ふだんの書き方（左が上の桁）に戻す"""
    return "".join(str(b) for b in reversed(bits))


writes, carries = add(nor, to_bits(5), to_bits(3), 0)
print("答え    ", show(writes))
print("繰り上がり", show(carries))


# 使うもの：1.3 節の nor

class Memory:
    def __init__(self, nor):
        self.nor, self.q, self.other = nor, 0, 1

    def step(self, to1, to0):
        """to1 が来たら 1、to0 が来たら 0 を覚える"""
        for _ in range(3):           # 落ち着くまで回す
            self.q = self.nor(to0, self.other)
            self.other = self.nor(to1, self.q)
        return self.q


# 使うもの：すぐ上の Memory

m = Memory(nor)
print("1 を入れる ", m.step(1, 0))
print("何もしない ", m.step(0, 0))
print("0 を入れる ", m.step(0, 1))
print("何もしない ", m.step(0, 0))


# ============================================================
# 第2章　歯車
# ============================================================

# 使うもの：第1章の to_bits、show

def turn(wheels, place, base):
    """place の歯車を 1 目盛り回す。隣を蹴った回数を返す"""
    kicks = 0
    while place < len(wheels):
        wheels[place] += 1
        if wheels[place] < base:
            break
        wheels[place] = 0        # 一周して隣を蹴る
        kicks += 1
        place += 1
    return kicks


wheels = to_bits(5)
print("はじめ      ", show(wheels))
for place in (0, 1):             # 3 は 2 と 1
    kicks = turn(wheels, place, base=2)
    print(f"{2 ** place} の桁を回す", show(wheels),
          f"蹴った回数 {kicks}")


# 使うもの：すぐ上の turn

wheels = [9, 9, 9, 0]
kicks = turn(wheels, 0, base=10)
print(show(wheels), "蹴った回数", kicks)


def foresee(xs, ys, base=10):
    """先に繰り上がりを全部決めてから、一度に進める"""
    sums = [x + y for x, y in zip(xs, ys)]
    come = [0]
    for s in sums:
        if s == base - 1:
            come.append(come[-1])     # 来たものを送る
        else:
            come.append(int(s >= base))
    return [(s + c) % base
            for s, c in zip(sums, come)]


print(show(foresee([9, 9, 9, 0], [1, 0, 0, 0])))
print("順に送る  :", [9 + n for n in (5, 20, 50)])
print("先回りする:", [9 + 1 for n in (5, 20, 50)])


# ============================================================
# 第3章　水と空気
# ============================================================

# 使うもの：第1章の add、to_bits、show

def air_nor(*inputs):
    """圧力（水柱のインチ）を受け取り、圧力を返す"""
    pushed = max(inputs) >= 3.0
    return 0.0 if pushed else 20 * 0.30


xs = [b * 6.0 for b in to_bits(5)]
ys = [b * 6.0 for b in to_bits(3)]
writes, carries = add(air_nor, xs, ys, 0.0)
print("左の桁から順の圧力", writes[::-1])
print("答え", show([int(p >= 3.0) for p in writes]))


# 使うもの：第1章の to_bits、show

def flodac_add(xs, ys):
    acc = [a ^ b for a, b in zip(xs, ys)]
    print("一段目", show(acc))
    starts = [i for i, b in enumerate(ys)
              if b == 1 and acc[i] == 0]
    for i in starts:
        i += 1
        while i < len(acc):
            acc[i] ^= 1
            if acc[i] == 1:
                break              # 1 になったら止まる
            i += 1
    print("二段目", show(acc))
    return acc


result = flodac_add(to_bits(5), to_bits(3))


# ============================================================
# 第4章　ビー玉
# ============================================================

# 使うもの：第1章の to_bits、show

def drop(flips, place):
    """place の板に玉を落とす。玉が通った桁を返す"""
    path = []
    while place < len(flips):
        path.append(2 ** place)
        if flips[place] == 0:
            flips[place] = 1
            break                  # 外へ抜ける
        flips[place] = 0
        place += 1                 # 次の桁へ進む
    return path


flips = to_bits(5)
print("はじめ", show(flips))
for place in (0, 1):
    path = drop(flips, place)
    print(f"{2 ** place} の桁へ", show(flips),
          "通った桁", path)


# ============================================================
# 第5章　リレー
# ============================================================

# 使うもの：第1章の add、to_bits、show

def relay_nor(*inputs):
    """入力は (値, 届いた時刻)。20 ミリ秒遅れる"""
    value = 0 if any(v for v, t in inputs) else 1
    return value, max(t for v, t in inputs) + 20


xs = [(b, 0) for b in to_bits(5)]
ys = [(b, 0) for b in to_bits(3)]
writes, carries = add(relay_nor, xs, ys, (0, 0))
print("答え", show([v for v, t in writes]))
for i, (v, t) in enumerate(writes, 1):
    print(f"{i} 桁目が決まるまで {t} ミリ秒")


# 使うもの：第1章の to_bits、show

def carry_line(xs, ys):
    """各桁に右から届く繰り上がりを、接点の道だけで決める"""
    line = [0]             # 1 桁目に届くものは無い
    for a, b in zip(xs, ys):
        if a == b:
            line.append(a)         # 1 なら電源
        else:
            line.append(line[-1])  # そのまま通す
    return line


xs, ys = to_bits(5), to_bits(3)
line = carry_line(xs, ys)
print("届いた繰り上がり", show(line[:4]))
total = [a ^ b ^ c for a, b, c in zip(xs, ys, line)]
print("答え      ", show(total))


class Relay:
    """電圧は、決められた電圧を 1.0 とした割合で渡す"""
    def __init__(self, on=0.8, off=0.3):
        self.on, self.off, self.closed = on, off, 0

    def step(self, volt):
        if volt >= self.on:
            self.closed = 1
        elif volt <= self.off:
            self.closed = 0
        return self.closed       # あいだなら、前のまま


r = Relay()
for volt in (0.0, 0.5, 1.0, 0.5, 0.0):
    print(f"電圧 {volt:.0%} -> {r.step(volt)}")


import math


def leak(meters, closed):
    """スイッチを切ったのに、コイルに残る電圧の割合"""
    w = 2 * math.pi * 50               # 50 ヘルツ
    henry = 24.6 if closed else 14.54  # 鉄片で変わる
    coil = complex(3750, w * henry)
    farad = 0.2e-6 * meters / 1000     # 電線のすき間
    wire = 1 / (1j * w * farad)
    return abs(coil / (coil + wire))


print("電線   止まっていたとき  入っていたとき")
for m in (100, 300, 500, 700):
    before, after = leak(m, 0), leak(m, 1)
    print(f"{m} m      {before:>4.0%}",
          f"        {after:>4.0%}")


import random


def switch_over(rng):
    """二つのリレーが動き終わる時刻（5〜20 ミリ秒のどこか）"""
    return rng.uniform(5, 20), rng.uniform(5, 20)


rng = random.Random(1)
trials = [switch_over(rng) for _ in range(1000)]
print("1 ミリ秒より長くずれた回数",
      sum(abs(a - b) > 1 for a, b in trials))
for look in (8, 12, 16, 20):
    wrong = sum(min(t) <= look < max(t)
                for t in trials)
    print(f"{look} ミリ秒後に見て、間違えた回数 {wrong}")


wave = [0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1]


def count(wave, wait):
    """wait 回続けて同じなら、変わったとみなす"""
    now, run, last, times = 0, 0, 0, 0
    for v in wave:
        run = run + 1 if v == last else 1
        last = v
        if run >= wait and v != now:
            now = v
            times += v
    return times


# 使うもの：すぐ上の wave、count

print("そのまま数える", count(wave, 1), "回")
print("4 回そろうまで待つ", count(wave, 4), "回")


# ============================================================
# 第6章　真空管
# ============================================================

# 使うもの：第1章の add、to_bits、show

def tube_nor(*inputs):
    """電圧（高い 1.0、低い 0.2）を受け取り、返す"""
    flows = max(inputs) >= 0.5
    return 0.2 if flows else 1.0


xs = [1.0 if b else 0.2 for b in to_bits(5)]
ys = [1.0 if b else 0.2 for b in to_bits(3)]
writes, carries = add(tube_nor, xs, ys, 0.2)
sent = [int(v >= 0.5) for v in carries]
answer = [int(v >= 0.5) for v in writes]
print("繰り上がり", show(sent))
print("答え      ", show(answer))


def pulse(ring):
    """合図一つで、1 の場所を隣へ移す"""
    carry = ring[9]          # 9 から 0 へ戻るなら 1
    return [ring[9]] + ring[:9], carry


ring = [0] * 10
ring[5] = 1
for n in range(1, 4):
    ring, carry = pulse(ring)
    print(f"合図 {n} つ目 -> {ring.index(1)}",
          f"繰り上がり {carry}")
print("記憶の部品：10 進 1 桁に", len(ring), "個")


HOURS = 24 * 365


def between_failures(years, count):
    """years 年もつ部品が count 個。次に切れるまで"""
    return years * HOURS / count


for count in (1, 100, 2000, 18000):
    h = between_failures(100, count)
    print(f"{count:>6} 本: {h:>9,.0f} 時間",
          f"（{h / 24:,.0f} 日）")


# ============================================================
# 第7章　トランジスタ
# ============================================================

# 使うもの：第1章の add、to_bits、show

def cmos_nor(a, b):
    up = (a == 0) and (b == 0)      # p 型 2 個を縦に
    down = (a == 1) or (b == 1)     # n 型 2 個を横に
    assert up != down               # どちらか一方だけ
    return 1 if up else 0


xs, ys = to_bits(5), to_bits(3)
writes, carries = add(cmos_nor, xs, ys, 0)
print("答え", show(writes))


import math


def inverter(v):
    """真ん中で急に落ちる坂。v は 0.0〜1.0"""
    return 1 / (1 + math.exp(12 * (v - 0.5)))


def chain(v, stages):
    seen = [v]
    for _ in range(stages):
        v = inverter(v)
        seen.append(v)
    return seen


for start in (0.05, 0.30, 0.45):
    seen = chain(start, 6)
    print(" ".join(f"{v:.2f}" for v in seen))


# 使うもの：7.3 節の chain

def stages_to_decide(start):
    """0.01 以下か 0.99 以上になるまでの段の数"""
    for n, v in enumerate(chain(start, 60)):
        if v <= 0.01 or v >= 0.99:
            return n
    return "決まらない"


for gap in (0.1, 0.01, 0.0001, 0.00000001, 0):
    n = stages_to_decide(0.5 + gap)
    print(f"真ん中からのずれ {gap:<8g} {n}")


# ============================================================
# 第8章　ゲームの中の石
# ============================================================

# 使うもの：第1章の add、to_bits、show

def torch(*inputs):
    """入力は (値, 届いた時刻の 0.1 秒単位)"""
    value = 0 if any(v for v, t in inputs) else 1
    return value, max(t for v, t in inputs) + 1


xs = [(b, 0) for b in to_bits(5)]
ys = [(b, 0) for b in to_bits(3)]
writes, carries = add(torch, xs, ys, (0, 0))
print("答え", show([v for v, t in writes]))
last = max(t for v, t in writes)
print("最後の桁まで", last / 10, "秒")


def travel(blocks, repeater_every=None):
    """粉を blocks 個進んだあとの信号の強さ"""
    power = 15
    for n in range(1, blocks + 1):
        power = max(0, power - 1)
        if repeater_every and n % repeater_every == 0:
            power = 15 if power > 0 else 0
    return power


for blocks in (5, 14, 15, 40):
    plain, fixed = travel(blocks), travel(blocks, 10)
    print(f"{blocks:>2} 個先: そのまま {plain:>2}",
          f" 10 個ごとに強め直す {fixed:>2}")


# ============================================================
# 第9章　0 と 1 を守る工夫
# ============================================================

import random


def send(stages, restore, rng):
    v = 1.0
    for _ in range(stages):
        v += rng.uniform(-0.2, 0.2)
        if restore:
            v = 1.0 if v >= 0.5 else 0.0
    return v >= 0.5


rng = random.Random(1)
for restore in (False, True):
    ok = sum(send(50, restore, rng)
             for _ in range(1000))
    name = "寄せ直す  " if restore else "そのまま渡す"
    print(name, f"1000 回のうち {ok} 回届いた")


def shared_voltage(count):
    """リレーを count 個同時につないだときの電圧の割合"""
    relays = 20 / count              # 並べると抵抗は減る
    return relays / (relays + 1)


for count in (1, 2, 4, 6):
    v = shared_voltage(count)
    state = "入る" if v >= 0.8 else "入る約束が無い"
    print(f"{count} 個同時: {v:.0%} {state}")


# ============================================================
# 第10章　材料を捨てる
# ============================================================

def add_one(tape):
    """右端から始めて、決まりの表だけで動く"""
    rules = {"1": ("0", "左へ"), "0": ("1", "止まる")}
    cells, place, steps = list(tape), len(tape) - 1, 0
    while place >= 0:
        cells[place], move = rules[cells[place]]
        steps += 1
        if move == "止まる":
            break
        place -= 1
    return "".join(cells), steps


tape = "0101"
for _ in range(3):
    tape, steps = add_one(tape)
    print(tape, f"{steps} 歩")


# 使うもの：第1章の add、to_bits、show

ONE = lambda a: lambda b: a       # 一つ目を選ぶ
ZERO = lambda a: lambda b: b      # 二つ目を選ぶ


def pure_nor(p, q):
    """どちらも ZERO のときだけ ONE。if も数字も使わない"""
    return p(ZERO)(q(ZERO)(ONE))


def look(p):
    """人が読めるように、最後に数字へ直す"""
    return p(1)(0)


xs = [ONE if b else ZERO for b in to_bits(5)]
ys = [ONE if b else ZERO for b in to_bits(3)]
writes, carries = add(pure_nor, xs, ys, ZERO)
print("答え", show([look(p) for p in writes]))


def times(n):
    """関数 f を n 回かける、という関数を作る"""
    def number(f):
        def run(x):
            for _ in range(n):
                x = f(x)
            return x
        return run
    return number


plus = lambda m, n: lambda f: lambda x: m(f)(n(f)(x))
eight = plus(times(5), times(3))
print(eight(lambda k: k + 1)(0))
print(eight(lambda s: s + "|")(""))


def swap(pair):
    a, b = pair
    return b, a


print(swap(("A の証拠", "B の証拠")))
