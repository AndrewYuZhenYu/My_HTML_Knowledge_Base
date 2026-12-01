"""Small semantic HTML/SVG diagrams replacing selected archive bitmaps."""
from __future__ import annotations

from html import escape
from math import cos, pi, sin


NATIVE = {
    'cpp-oop/09 模板与类属机制.md': ('cpp_instantiate_', 'cpp_push_'),
    'cpp-oop/10 库与模块开发基础.md': ('cpp10_compile_', 'cpp10_try_', 'cpp10_raii_'),
    'cpp-oop/11 泛型算法与标准容器.md': ('cpp11_range_', 'cpp11_realloc_', 'cpp11_remove_'),
    'physics/17 波动光学.md': ('optics_young_fringe_', 'optics_single_d4e', 'optics_grating_period_'),
}


def card(title: str, detail: str = '', tone: str = '') -> str:
    return f'<div class="archive-card {tone}"><b>{escape(title)}</b><small>{escape(detail)}</small></div>'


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
    if name.startswith('cpp_instantiate_'):
        return ('模板规则与实例', flow(card('template<class T>', '函数或类的生成规则'), card('T = int', '编译期指定或推导实参', 'accent'), card('maxZ<int> / Stack<int>', '具体函数或具体类型'), card('对象或调用', '运行时使用')))
    if name.startswith('cpp_push_'):
        before = flow(card('pTop', '指向旧栈顶'), card('旧结点', 'next → …'))
        after = flow(card('pTop', '改指向新结点', 'accent'), card('新结点', 'next 指向旧栈顶', 'accent'), card('旧结点', '原链保持连接'))
        return ('链栈入栈的指针顺序', f'<div class="archive-two"><div><strong>操作前</strong>{before}</div><div><strong>操作后</strong>{after}</div></div><p class="archive-rule"><code>newNode-&gt;next = pTop;</code> 然后 <code>pTop = newNode;</code></p>')
    if name.startswith('cpp10_compile_'):
        return ('多翻译单元的编译与链接', f'<div class="archive-two"><div>{flow(card('main.cpp + 头文件', '翻译单元 A'), card('main.o', '独立编译', 'accent'))}</div><div>{flow(card('math.cpp + 头文件', '翻译单元 B'), card('math.o', '独立编译', 'accent'))}</div></div>{flow(card('main.o + math.o', '目标文件'), card('链接器', '解析外部符号', 'accent'), card('程序 / 库', '最终产物'))}')
    if name.startswith('cpp10_try_'):
        return ('异常处理的两条控制路径', f'<div class="archive-two"><div><strong>正常返回</strong>{flow(card('try', '执行受保护代码'), card('后续语句', '跳过 catch', 'accent'))}</div><div><strong>抛出异常</strong>{flow(card('throw', '创建异常对象'), card('栈展开', '销毁局部对象'), card('匹配 catch', '处理异常', 'accent'))}</div></div>')
    if name.startswith('cpp10_raii_'):
        return ('RAII 在异常路径上释放资源', flow(card('构造对象', '取得资源'), card('执行操作', '可能抛出异常'), card('栈展开', '对象离开作用域'), card('析构函数', '自动释放资源', 'accent')))
    if name.startswith('cpp11_range_'):
        cells = ''.join(f'<span class="archive-cell">{i}</span>' for i in (2, 4, 6, 8))
        return ('半开区间与尾后迭代器', f'<div class="archive-array">{cells}<span class="archive-cell ghost">end</span></div><div class="archive-labels"><span>begin → 首元素</span><span>[begin, end) 包含 4 项</span><span>end → 尾后，不可解引用</span></div>')
    if name.startswith('cpp11_realloc_'):
        return ('vector 扩容与迭代器失效', f'<div class="archive-two"><div><strong>旧缓冲区 · capacity = 3</strong><div class="archive-array">{card('A')}{card('B')}{card('C')}</div></div><div><strong>新缓冲区 · capacity ≥ 4</strong><div class="archive-array">{card('A', tone='accent')}{card('B', tone='accent')}{card('C', tone='accent')}{card('D', tone='accent')}</div></div></div><p class="archive-rule">重新分配后，指向旧缓冲区的指针、引用和迭代器全部失效。</p>')
    if name.startswith('cpp11_remove_'):
        return ('remove–erase 的两个阶段', f'<div class="archive-two"><div><strong>remove 后 · size 仍为 5</strong><div class="archive-array">{card('1')}{card('3')}{card('4')}{card('尾部')}{card('尾部')}</div><small>返回新的逻辑末尾；尾部对象仍存在，值不指定。</small></div><div><strong>erase 后 · size 为 3</strong><div class="archive-array">{card('1', tone='accent')}{card('3', tone='accent')}{card('4', tone='accent')}</div><small>erase(newEnd, end) 实际缩短容器。</small></div></div>')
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
