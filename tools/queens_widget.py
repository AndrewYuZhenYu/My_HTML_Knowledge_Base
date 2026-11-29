"""Inline N-queens explorer for the stack and queue chapter."""


def render():
    return '''<section class="queens-widget" aria-label="N 皇后回溯交互演示">
  <div class="queens-head"><div><strong>交互演示 · N 皇后回溯</strong><p>逐步观察尝试、冲突剪枝、入栈与回溯；行列编号从 0 开始。</p></div></div>
  <div class="queens-controls">
    <label>规模 N <select data-role="size"><option value="4">4 皇后</option><option value="5">5 皇后</option><option value="6">6 皇后</option><option value="7">7 皇后</option><option value="8">8 皇后</option></select></label>
    <button type="button" data-action="play">播放</button><button type="button" data-action="prev">上一步</button><button type="button" data-action="next">下一步</button><button type="button" data-action="reset">重置</button>
    <label class="queens-speed">速度 <input type="range" data-role="speed" min="1" max="10" value="4" aria-label="播放速度"></label>
  </div>
  <div class="queens-layout">
    <div class="queens-main">
      <div class="queens-board" data-role="board" role="img" aria-label="皇后棋盘"></div>
      <div class="queens-progress"><output data-role="progress">0 / 0</output><input type="range" data-role="step" min="0" max="0" value="0" aria-label="推演进度"></div>
      <div class="queens-status" data-role="status" role="status" aria-live="polite"></div>
      <div class="queens-code" data-role="code" aria-label="算法步骤"></div>
    </div>
    <div class="queens-side">
      <div class="queens-panel"><strong>运行统计</strong><div class="queens-stats"><span>尝试次数<b data-stat="tries">0</b></span><span>冲突剪枝<b data-stat="conflicts">0</b></span><span>回溯次数<b data-stat="backtracks">0</b></span><span>已找到解<b data-stat="solutions">0</b></span></div></div>
      <div class="queens-panel"><strong>放置栈 <code>col</code> <small data-role="stack-size">size = 0</small></strong><div class="queens-stack" data-role="stack"></div></div>
      <div class="queens-panel"><strong>已找到的解 <small>点击预览</small></strong><div class="queens-solutions" data-role="solutions"></div></div>
    </div>
  </div>
</section>'''
