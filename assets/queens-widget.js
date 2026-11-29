/* N-queens search timeline, scoped to the chapter's inline explorer. */
(() => {
  const widget = document.querySelector('.queens-widget');
  if (!widget) return;
  const find = selector => widget.querySelector(selector);
  const ui = {
    size: find('[data-role="size"]'), speed: find('[data-role="speed"]'),
    board: find('[data-role="board"]'), step: find('[data-role="step"]'),
    progress: find('[data-role="progress"]'), status: find('[data-role="status"]'),
    code: find('[data-role="code"]'), stack: find('[data-role="stack"]'),
    stackSize: find('[data-role="stack-size"]'), solutions: find('[data-role="solutions"]'),
    play: find('[data-action="play"]'), prev: find('[data-action="prev"]'),
    next: find('[data-action="next"]'), reset: find('[data-action="reset"]')
  };
  const codeLines = [
    'if (row == n) { answers.push_back(col); return; }',
    'for (int c = 0; c < n; ++c) {',
    '  if (col[r] == c || abs(col[r] - c) == row - r) continue;',
    '  col.push_back(c);',
    '  solveQueens(n, row + 1, col, answers);',
    '  col.pop_back();',
    '}'
  ];
  let n = 4, steps = [], solutions = [], index = 0, timer = null, preview = null;

  function generate(size) {
    const frames = [], found = [], col = [];
    let tries = 0, conflicts = 0, backtracks = 0;
    const record = (type, row, attempt, line, message, attacker = null) => {
      frames.push({type, row, attempt, line, message, attacker,
        stack: col.slice(), solutionCount: found.length,
        stats: {tries, conflicts, backtracks}});
    };
    record('init', 0, -1, 1, `初始化 ${size}×${size} 空棋盘，从第 0 行开始搜索。`);
    function search(row) {
      if (row === size) {
        found.push(col.slice());
        record('solution', row, -1, 0, `找到第 ${found.length} 组解：[${col.join(', ')}]。`);
        return;
      }
      for (let c = 0; c < size; c++) {
        tries++;
        record('try', row, c, 1, `尝试第 ${row} 行、第 ${c} 列。`);
        let attacker = null;
        for (let r = 0; r < row; r++) {
          if (col[r] === c || Math.abs(col[r] - c) === row - r) {
            attacker = {row: r, col: col[r], kind: col[r] === c ? '同列' : '斜线'};
            break;
          }
        }
        if (attacker) {
          conflicts++;
          record('conflict', row, c, 2,
            `(${row}, ${c}) 与 (${attacker.row}, ${attacker.col}) ${attacker.kind}冲突，跳过。`, attacker);
          continue;
        }
        col.push(c);
        record('place', row, c, 3, `(${row}, ${c}) 合法，执行 col.push_back(${c})，进入下一层。`);
        search(row + 1);
        col.pop();
        backtracks++;
        record('backtrack', row, c, 5, `执行 col.pop_back()，撤销 (${row}, ${c})，继续尝试下一列。`);
      }
    }
    search(0);
    return {frames, found};
  }

  function attackPath(a, row, col) {
    const path = new Set();
    const dr = Math.sign(row - a.row), dc = Math.sign(col - a.col);
    for (let r = a.row + dr, c = a.col + dc; r !== row || c !== col; r += dr, c += dc)
      path.add(`${r},${c}`);
    return path;
  }

  function render() {
    const frame = steps[index], shown = preview || frame.stack;
    const path = !preview && frame.attacker ? attackPath(frame.attacker, frame.row, frame.attempt) : new Set();
    ui.board.style.gridTemplateColumns = `repeat(${n}, minmax(0, 1fr))`;
    const cells = document.createDocumentFragment();
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
      const cell = document.createElement('div');
      cell.className = `queens-cell ${(r + c) % 2 ? 'dark' : 'light'}`;
      const coord = document.createElement('small');
      coord.textContent = `${r},${c}`;
      cell.append(coord);
      const hasQueen = shown[r] === c;
      if (hasQueen) cell.append(document.createTextNode('♛'));
      if (preview || frame.type === 'solution') {
        if (hasQueen) cell.classList.add('solution');
      } else if (frame.row === r && frame.attempt === c) {
        cell.classList.add(frame.type);
        if (frame.type === 'try') cell.append(document.createTextNode('♛'));
        if (frame.type === 'conflict') cell.append(document.createTextNode('×'));
        if (frame.type === 'backtrack') cell.append(document.createTextNode('↩'));
      } else if (frame.attacker && frame.type === 'conflict') {
        if (frame.attacker.row === r && frame.attacker.col === c) cell.classList.add('attacker');
        else if (path.has(`${r},${c}`)) cell.classList.add('attack-path');
      }
      cells.append(cell);
    }
    ui.board.replaceChildren(cells);
    ui.board.setAttribute('aria-label', preview ? `预览解 ${preview.join(', ')}` : frame.message);
    ui.progress.value = `${index} / ${steps.length - 1}`;
    ui.step.max = steps.length - 1;
    ui.step.value = index;
    ui.status.dataset.state = preview ? 'solution' : frame.type;
    ui.status.textContent = preview ? `预览解：[${preview.join(', ')}]。选择进度或按播放返回推演。` : frame.message;
    const code = document.createDocumentFragment();
    codeLines.forEach((line, i) => {
      const el = document.createElement('div');
      el.textContent = line;
      if (i === (preview ? 0 : frame.line)) el.className = 'active';
      code.append(el);
    });
    ui.code.replaceChildren(code);
    for (const [name, value] of Object.entries({...frame.stats, solutions: frame.solutionCount}))
      find(`[data-stat="${name}"]`).textContent = value;
    ui.stackSize.textContent = `size = ${shown.length}`;
    const stack = document.createDocumentFragment();
    if (!shown.length) stack.textContent = '栈为空：col = []';
    else shown.forEach((c, row) => {
      const el = document.createElement('div');
      el.textContent = `row = ${row}　col[${row}] = ${c}`;
      if (row === shown.length - 1) el.className = 'top';
      stack.append(el);
    });
    ui.stack.replaceChildren(stack);
    const chips = document.createDocumentFragment();
    if (!frame.solutionCount) chips.textContent = '暂未找到完整解';
    else for (let i = 0; i < frame.solutionCount; i++) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = `#${i + 1} [${solutions[i].join(', ')}]`;
      if (preview === solutions[i]) button.className = 'active';
      button.addEventListener('click', () => { stop(); preview = solutions[i]; render(); });
      chips.append(button);
    }
    ui.solutions.replaceChildren(chips);
    ui.prev.disabled = index === 0;
    ui.next.disabled = index === steps.length - 1;
  }

  function stop() {
    if (timer !== null) clearInterval(timer);
    timer = null;
    ui.play.textContent = '播放';
  }
  function start() {
    preview = null;
    if (index === steps.length - 1) index = 0;
    render();
    ui.play.textContent = '暂停';
    const delay = Math.max(60, 920 - Number(ui.speed.value) * 85);
    timer = setInterval(() => {
      if (index < steps.length - 1) { index++; render(); }
      else stop();
    }, delay);
  }
  function init(size) {
    stop(); preview = null; n = size; index = 0;
    const result = generate(size);
    steps = result.frames; solutions = result.found;
    render();
  }
  ui.size.addEventListener('change', () => init(Number(ui.size.value)));
  ui.play.addEventListener('click', () => timer === null ? start() : stop());
  ui.prev.addEventListener('click', () => { stop(); preview = null; index = Math.max(0, index - 1); render(); });
  ui.next.addEventListener('click', () => { stop(); preview = null; index = Math.min(steps.length - 1, index + 1); render(); });
  ui.reset.addEventListener('click', () => { stop(); preview = null; index = 0; render(); });
  ui.step.addEventListener('input', () => { stop(); preview = null; index = Number(ui.step.value); render(); });
  ui.speed.addEventListener('input', () => { if (timer !== null) { stop(); start(); } });
  init(4);
})();
