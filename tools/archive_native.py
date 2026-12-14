"""Small semantic HTML/SVG diagrams replacing selected archive bitmaps."""
from __future__ import annotations

from html import escape
from math import cos, pi, sin


NATIVE = {
    'calculus/高等数学_微积分总笔记.md': ('calculus_abs_segments_',),
    'linear-algebra/线性代数与高等代数总笔记.md': ('la_detstretch_',),
    'probability/概率论与数理统计总笔记.md': ('prob_007_',),
    'data-structures/10 内部排序与外部排序.md': ('sort_stability_',),
    'discrete-math/12 序偶与笛卡尔积、二元关系.md': ('rel_product_',),
    'discrete-math/13 二元关系的运算与性质.md': ('rel_union_',),
    'discrete-math/14 关系的运算.md': ('rel_union_intersection_',),
    'physics/18 光的偏振.md': ('physics_pol_projection_',),
    'cpp-oop/09 模板与类属机制.md': ('cpp_instantiate_', 'cpp_push_'),
    'cpp-oop/10 库与模块开发基础.md': ('cpp10_compile_', 'cpp10_try_', 'cpp10_raii_'),
    'cpp-oop/11 泛型算法与标准容器.md': ('cpp11_range_', 'cpp11_realloc_', 'cpp11_remove_'),
    'physics/17 波动光学.md': ('optics_young_fringe_', 'optics_single_d4e', 'optics_grating_period_'),
}


def card(title: str, detail: str = '', tone: str = '', *, code_title: bool | str = False, code_detail: str = '') -> str:
    label, caption = escape(title), escape(detail)
    # Explicit, reviewed fragments only; mathematical diagrams never enable this.
    if code_title:
        part = title if code_title is True else code_title
        label = label.replace(escape(part), f'<code class="semantic-code">{escape(part)}</code>', 1)
    if code_detail:
        caption = caption.replace(escape(code_detail), f'<code class="semantic-code">{escape(code_detail)}</code>', 1)
    return f'<div class="archive-card {tone}"><b>{label}</b><small>{caption}</small></div>'


def flow(*parts: str) -> str:
    return '<div class="archive-flow">' + '<span class="archive-arrow" aria-hidden="true">→</span>'.join(parts) + '</div>'


def plot(fn, xmin: float, xmax: float, marks: list[tuple[float, str]], label: str, ordinate: str = 'I/I₀') -> str:
    left, right, top, bottom = 54, 716, 28, 196
    coords = []
    for i in range(601):
        x = xmin + (xmax - xmin) * i / 600
        y = max(0, min(1, fn(x)))
        coords.append(f'{left + (right-left)*i/600:.1f},{bottom-(bottom-top)*y:.1f}')
    ticks = ''.join(
        f'<line x1="{left+(right-left)*(x-xmin)/(xmax-xmin):.1f}" y1="{bottom}" x2="{left+(right-left)*(x-xmin)/(xmax-xmin):.1f}" y2="{bottom+7}"/>'
        f'<text x="{left+(right-left)*(x-xmin)/(xmax-xmin):.1f}" y="{bottom+25}" text-anchor="middle">{escape(title)}</text>'
        for x, title in marks
    )
    return (f'<svg viewBox="0 0 770 250" role="img" aria-label="{escape(label)}" class="archive-plot">'
            f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}"/>'
            f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}"/>'
            f'<text x="18" y="33">{escape(ordinate)}</text><text x="730" y="235">{escape(label)}</text>'
            f'{ticks}<polyline points="{" ".join(coords)}"/></svg>')


def diagram(name: str) -> tuple[str, str]:
    if name.startswith('calculus_abs_segments_'):
        return ('绝对值的分段定义', f"""<div class="archive-two"><div>{flow(card('x < 0', '取相反数'), card('|x| = −x', '结果非负', 'accent'))}</div><div>{flow(card('x ≥ 0', '保留原值'), card('|x| = x', '结果非负', 'accent'))}</div></div><p class="archive-rule">在 x = 0 处两段都得到 0。</p>""")
    if name.startswith('la_detstretch_'):
        return ('行列式给出有向面积倍率', '<svg viewBox="0 0 700 245" role="img" aria-label="单位正方形经矩阵变换成为面积为二的平行四边形" class="archive-plot"><g fill="none" stroke="currentColor" stroke-width="2"><path d="M60 190H645M100 215V20"/><path d="M130 170h100v-100H130z" stroke="#4680c8"/><path d="M350 170L510 170 530 45 370 45Z" stroke="#d18a3e"/></g><g fill="currentColor" font-size="16"><text x="150" y="195">单位面积 1</text><text x="385" y="205">|det A| = 2</text><text x="290" y="110">A →</text></g></svg><p class="archive-rule">变换后的面积等于原面积乘 |det A|；det A 的符号还记录定向是否反转。</p>')
    if name.startswith('prob_007_'):
        cells = ''.join(f'<span class="archive-cell {"accent" if i+j==7 else ""}" title="{i}+{j}={i+j}">{i+j}</span>' for i in range(1,7) for j in range(1,7))
        return ('两枚骰子的有序样本空间', f'<div class="archive-dice-grid" role="img" aria-label="六乘六的样本空间，点数和为七的六格突出显示">{cells}</div><p class="archive-rule">36 个等可能有序结果中，点数和为 7 的结果有 6 个，概率为 6/36 = 1/6。</p>')
    if name.startswith('sort_stability_'):
        return ('排序稳定性：相同关键字保持先后顺序', f"""<div class="archive-two"><div><strong>排序前</strong>{flow(card('12A', '先出现'), card('8'), card('12B', '后出现'))}</div><div><strong>稳定排序后</strong>{flow(card('8', tone='accent'), card('12A', '仍在前', 'accent'), card('12B', '仍在后', 'accent'))}</div></div>""")
    if name.startswith('rel_product_'):
        return ('笛卡尔积列出所有有序配对', flow(card('A = {1, 2}', '第一个分量'), card('B = {a, b}', '第二个分量'), card('A × B', '(1,a), (1,b), (2,a), (2,b)', 'accent')))
    if name.startswith('rel_union_'):
        return ('关系并集保留属于任一关系的序偶', flow(card('R', '(1,1), (1,2)'), card('S', '(1,2), (2,1)'), card('R ∪ S', '(1,1), (1,2), (2,1)', 'accent')))
    if name.startswith('physics_pol_projection_'):
        return ('线偏振光在检偏器方向上的投影', '<svg viewBox="0 0 700 240" role="img" aria-label="振幅 E0 投影到与其夹角 theta 的透振方向，得到 E0 cos theta" class="archive-plot"><g fill="none" stroke="currentColor" stroke-width="3"><path d="M120 185L390 45" stroke="#4680c8"/><path d="M120 185L520 185" stroke="#d18a3e"/><path d="M390 45V185" stroke-dasharray="6 5"/><path d="M190 185A70 70 0 0 0 181 154"/></g><g fill="currentColor" font-size="16"><text x="253" y="90">E₀</text><text x="305" y="212">E₀ cos θ</text><text x="201" y="169">θ</text></g></svg><p class="archive-rule">透射振幅是 E₀ cos θ，因此透射强度 I = I₀ cos²θ（马吕斯定律）。</p>')
    if name.startswith('rel_union_intersection_'):
        return ('关系矩阵的并与交逐格计算', '<div class="archive-two"><div><strong>并：任一位置为 1</strong><p class="archive-rule">0∨0=0，0∨1=1，1∨0=1，1∨1=1。</p></div><div><strong>交：两个位置均为 1</strong><p class="archive-rule">0∧0=0，0∧1=0，1∧0=0，1∧1=1。</p></div></div>')
    if name.startswith('cpp_instantiate_'):
        return ('模板规则与实例', flow(card('template<class T>', '函数或类的生成规则', code_title=True), card('T = int', '编译期指定或推导实参', 'accent', code_title=True), card('maxZ<int> / Stack<int>', '具体函数或具体类型', code_title=True), card('对象或调用', '运行时使用')))
    if name.startswith('cpp_push_'):
        before = flow(card('pTop', '指向旧栈顶', code_title=True), card('旧结点', 'next → …', code_detail='next'))
        after = flow(card('pTop', '改指向新结点', 'accent', code_title=True), card('新结点', 'next 指向旧栈顶', 'accent', code_detail='next'), card('旧结点', '原链保持连接'))
        return ('链栈入栈的指针顺序', f'<div class="archive-two"><div><strong>操作前</strong>{before}</div><div><strong>操作后</strong>{after}</div></div><p class="archive-rule"><code>newNode-&gt;next = pTop;</code> 然后 <code>pTop = newNode;</code></p>')
    if name.startswith('cpp10_compile_'):
        return ('多翻译单元的编译与链接', f"""<div class="archive-two"><div>{flow(card('main.cpp + 头文件', '翻译单元 A', code_title='main.cpp'), card('main.o', '独立编译', 'accent', code_title=True))}</div><div>{flow(card('math.cpp + 头文件', '翻译单元 B', code_title='math.cpp'), card('math.o', '独立编译', 'accent', code_title=True))}</div></div>{flow(card('main.o + math.o', '目标文件', code_title=True), card('链接器', '解析外部符号', 'accent'), card('程序 / 库', '最终产物'))}""")
    if name.startswith('cpp10_try_'):
        return ('异常处理的两条控制路径', f"""<div class="archive-two"><div><strong>正常返回</strong>{flow(card('try', '执行受保护代码', code_title=True), card('后续语句', '跳过 catch', 'accent', code_detail='catch'))}</div><div><strong>抛出异常</strong>{flow(card('throw', '创建异常对象', code_title=True), card('栈展开', '销毁局部对象'), card('匹配 catch', '处理异常', 'accent', code_title='catch'))}</div></div>""")
    if name.startswith('cpp10_raii_'):
        return ('RAII 在异常路径上释放资源', flow(card('构造对象', '取得资源'), card('执行操作', '可能抛出异常'), card('栈展开', '对象离开作用域'), card('析构函数', '自动释放资源', 'accent')))
    if name.startswith('cpp11_range_'):
        cells = ''.join(f'<span class="archive-cell">{i}</span>' for i in (2, 4, 6, 8))
        return ('半开区间与尾后迭代器', f'<div class="archive-array">{cells}<span class="archive-cell ghost"><code class="semantic-code">end</code></span></div><div class="archive-labels"><span><code class="semantic-code">begin</code> → 首元素</span><span><code class="semantic-code">[begin, end)</code> 包含 4 项</span><span><code class="semantic-code">end</code> → 尾后，不可解引用</span></div>')
    if name.startswith('cpp11_realloc_'):
        return ('vector 扩容与迭代器失效', f"""<div class="archive-two"><div><strong>旧缓冲区 · <code class="semantic-code">capacity</code> = 3</strong><div class="archive-array">{card('A')}{card('B')}{card('C')}</div></div><div><strong>新缓冲区 · <code class="semantic-code">capacity</code> ≥ 4</strong><div class="archive-array">{card('A', tone='accent')}{card('B', tone='accent')}{card('C', tone='accent')}{card('D', tone='accent')}</div></div></div><p class="archive-rule">重新分配后，指向旧缓冲区的指针、引用和迭代器全部失效。</p>""")
    if name.startswith('cpp11_remove_'):
        return ('remove–erase 的两个阶段', f"""<div class="archive-two"><div><strong><code class="semantic-code">remove</code> 后 · <code class="semantic-code">size</code> 仍为 5</strong><div class="archive-array">{card('1')}{card('3')}{card('4')}{card('尾部')}{card('尾部')}</div><small>返回新的逻辑末尾；尾部对象仍存在，值不指定。</small></div><div><strong><code class="semantic-code">erase</code> 后 · <code class="semantic-code">size</code> 为 3</strong><div class="archive-array">{card('1', tone='accent')}{card('3', tone='accent')}{card('4', tone='accent')}</div><small><code class="semantic-code">erase(newEnd, end)</code> 实际缩短容器。</small></div></div>""")
    if name.startswith('optics_young_fringe_'):
        return ('双缝干涉光强与条纹位置', plot(lambda x: cos(pi*x)**2, -3, 3, [(i, str(i)) for i in range(-3, 4)], 'x / Δx', 'I/Imax') + '<p class="archive-rule">整数刻度为明纹中心；半整数处为暗纹。Δx ≈ Dλ/(nd)。</p>')
    if name.startswith('optics_single_d4e'):
        return ('单缝衍射的归一化光强', plot(lambda u: 1 if abs(u) < 1e-10 else (sin(u)/u)**2, -4*pi, 4*pi, [(i*pi, f'{i}π' if i else '0') for i in range(-4, 5)], 'u') + '<p class="archive-rule">I/I₀ = (sin u/u)²；u = πa sinθ/λ。±π 是中央主极大的第一对零点。</p>')
    if name.startswith('optics_grating_period_'):
        units = ''.join('<span class="archive-slit">a · 透光</span><span class="archive-opaque">b · 遮光</span>' for _ in range(3))
        return ('光栅常数与缝宽', f'<div class="archive-grating">{units}</div><div class="archive-labels"><span>一个周期 d = a + b</span><span>相邻缝中心间距为 d</span></div>')
    raise KeyError(name)


def render(name: str, caption: str) -> str:
    title, body = diagram(name)
    return (f'<figure class="archive-native"><div class="archive-native-head"><strong>{escape(title)}</strong><span>网页原生图示</span></div>'
            f'{body}<figcaption>{escape(caption)}</figcaption></figure>')
