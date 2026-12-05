# x86-64（AMD64）Intel 汇编语言手册

> [!abstract] 使用范围
> 面向 Windows x64 开发、计算机组成原理与机器级代码阅读，也兼顾 Linux 下的 Intel 风格汇编。以 Microsoft x64 ABI、MASM（ml64.exe）为 Windows 主线，以 NASM 和 GNU Assembler 的 Intel 模式为跨平台补充。
>
> Intel 与 AT&T 是同一 x86 指令集的不同语法，而 Windows 和 Linux 的函数调用约定是另一层差异。第 09、10 册的寄存器、条件码及底层指令含义仍然适用；本册从具体 Intel 写法重新建立阅读能力，重点解决汇编器方言、Windows 参数传递和平台切换问题。课件中的 Intel/AT&T 对照是语法参考，Windows ABI 及 MASM 实践为额外补充，不声称属于课件的考试要求。

## 章节索引

- [[#0. 先理解三个容易混淆的概念]]
- [[#1. Intel 语法从零开始]]
- [[#2. 寄存器、数据和寻址]]
- [[#3. 常见整数指令：阅读与书写]]
- [[#4. 条件码、分支与循环]]
- [[#5. Microsoft x64 ABI（Windows 核心）]]
- [[#6. MASM 语法、完整工程与调试]]
- [[#7. NASM：跨平台 Intel 风格的实践]]
- [[#8. GNU Assembler 的 Intel 模式]]
- [[#9. 浮点、向量与 Windows ABI]]
- [[#10. 机器码、栈与常见优化形态]]
- [[#11. Windows 和 Linux 的调试方法]]
- [[#12. 跨平台 ABI 对照与完整移植算例]]
- [[#13. 进阶专题：系统与底层编程的边界]]
- [[#14. 自测题与完整答案]]
- [[#15. 官方文档与继续学习]]

---

## 0. 先理解三个容易混淆的概念

### 0.1 x86-64、Intel 语法和 Windows x64 ABI

| 概念 | 回答的问题 |
|---|---|
| x86-64 ISA | CPU 能执行什么指令？有哪些寄存器和寻址方式？ |
| Intel 语法 | 同一条机器指令如何书写？ |
| MASM/NASM/GAS | 哪个程序将汇编文本转换为目标文件？伪指令是什么？ |
| Microsoft x64 ABI | Windows 上函数如何传参数、返回、保存寄存器和展开栈？ |
| System V AMD64 ABI | Linux 等系统中的另一套 64 位二进制接口规则 |

例如 `mov rax, rcx` 是 Intel 风格，执行 RAX=RCX。它并不能说明当前运行于 Windows。Linux 也可以编译这条指令，只是 RCX 在普通函数调用时未必代表第一个参数。

### 0.2 三种汇编器的基本选择

| 汇编器 | 常见文件 | 常见平台与目标 |
|---|---|---|
| Microsoft MASM `ml64` | `.asm` | Windows COFF `.obj`，与 MSVC 链接器配合 |
| NASM `nasm` | `.asm` | ELF64、Win64 COFF 等，通过 `-f` 选择 |
| GNU `as` | `.s` / `.S` | Linux ELF 为主，支持 `.intel_syntax noprefix` |

这些方言都采用 Intel 风格的核心操作数顺序，但节声明、符号导出、数据声明、宏、表达式及重定位语法不同。不要在 MASM 源文件中随意插入 NASM 的 `section .text`，也不要把 `PROC` 当成可直接执行的 CPU 指令。

### 0.3 Windows 环境搭建

安装 Visual Studio 或 Visual Studio Build Tools，选择包含 MSVC x64/x86 编译工具及 Windows SDK 的 C++ 工作负载。在开始菜单打开 **x64 Native Tools Command Prompt for VS**（名称可能随版本变化）。

```bat
where cl
where ml64
where link
where dumpbin
```

若普通 PowerShell 找不到这些程序，不一定是安装失败，可能只是尚未初始化工具链环境。使用开发者命令提示符或按 Microsoft 文档运行对应的环境设置脚本。本文不假定 Visual Studio 安装在固定路径。

Windows x64 原生编程使用 `ml64.exe`；`ml.exe` 常用于 32 位 MASM。MSVC x64 不支持传统的 `__asm { ... }` 内联汇编，应使用独立 ASM 文件或编译器 intrinsics。

### 0.4 Linux 中学习 Intel 语法

```bash
sudo apt update
sudo apt install build-essential binutils gdb nasm
nasm -v
```

编译 C 时直接得到 Intel 风格汇编：

```bash
gcc -m64 -O0 -S -masm=intel example.c -o example.s
objdump -d -M intel example
```

前者是 GNU assembler 可处理的 Intel 方言，不保证可以直接交给 NASM 或 MASM。后者只改变反汇编显示，不修改文件中的机器代码。

## 1. Intel 语法从零开始

### 1.1 最基本的数据传送

```asm
mov eax, 10       ; EAX = 10（同时清零 RAX 高 32 位）
mov ecx, 20       ; ECX = 20
add eax, ecx      ; EAX = EAX + ECX = 30
```

在 MASM/NASM 中分号 `;` 引出注释。GAS 的 Intel 模式仍常使用 `#` 作为注释；分号在 GAS x86 语法中可分隔语句，因此不要机械复制 MASM 注释。

一般双操作数 Intel 指令的格式是 `指令 目的, 源`。AT&T 的常见顺序相反。`sub eax,ecx` 表示 EAX-ECX。

### 1.2 立即数、寄存器、内存

| Intel 写法（以 MASM/GAS Intel 常见形式为例） | 含义 |
|---|---|
| `10` | 十进制常数 |
| `0FFh` | MASM 的十六进制常数 255，开头补 0 避免识别为名称 |
| `0xff` | NASM/GAS 常见十六进制形式，不作为本册 MASM 常用写法 |
| `eax` | EAX 寄存器中的值 |
| `[rax]` | RAX 指向的内存 |
| `[rbp-8]` | RBP 减 8 后的内存位置 |
| `[rbx+rcx*4+16]` | 基址+比例索引+位移 |

例如 RAX=1000，地址 1000 的 4 字节值为 42。`mov ecx,eax` 得到 1000；`mov ecx,[rax]` 得到 42；`lea rcx,[rax+4]` 得到 1004。LEA 不读内存。

### 1.3 内存操作数宽度必须明确

当一个寄存器操作数已确定宽度时，通常无需再写内存大小。否则常需显式说明。

| 大小 | MASM/GAS Intel | NASM |
|---|---|---|
| 8 位 | `BYTE PTR [rax]` | `byte [rax]` |
| 16 位 | `WORD PTR [rax]` | `word [rax]` |
| 32 位 | `DWORD PTR [rax]` | `dword [rax]` |
| 64 位 | `QWORD PTR [rax]` | `qword [rax]` |

```asm
mov BYTE PTR [rax], 1      ; 写 1 字节（MASM）
mov DWORD PTR [rax], 1     ; 写 4 字节
mov QWORD PTR [rax], 1     ; 写 8 字节（立即数编码有范围限制）
```

这些片段假定 RAX 指向合法且大小足够的可写内存。`mov [rax],1` 的宽度未必可推断；汇编器通常会要求明确大小。普通 MOV 也不能同时有两个显式内存操作数。

### 1.4 常用 Intel 与 AT&T 转换表

| 指令作用 | Intel | AT&T |
|---|---|---|
| 将 5 装入 EAX | `mov eax,5` | `movl $5,%eax` |
| RAX=RBX | `mov rax,rbx` | `movq %rbx,%rax` |
| 读取 32 位内存 | `mov eax,[rbp-4]` | `movl -4(%rbp),%eax` |
| 写入 32 位内存 | `mov [rbp-4],eax` | `movl %eax,-4(%rbp)` |
| 写入 8 位立即数 | `mov BYTE PTR [rax],7` | `movb $7,(%rax)` |
| 有效地址 | `lea rax,[rdi+rsi*4+8]` | `leaq 8(%rdi,%rsi,4),%rax` |
| 加 | `add rax,rbx` | `addq %rbx,%rax` |
| 减 | `sub rax,rbx` | `subq %rbx,%rax` |
| 比较 | `cmp eax,ecx` | `cmpl %ecx,%eax` |
| 测试 | `test eax,eax` | `testl %eax,%eax` |
| 符号扩展 | `movsx eax,al` | `movsbl %al,%eax` |
| 零扩展 | `movzx eax,al` | `movzbl %al,%eax` |
| 32→64 有符号扩展 | `movsxd rax,edi` | `movslq %edi,%rax` |
| 三操作数乘法 | `imul rax,rcx,5` | `imulq $5,%rcx,%rax` |
| 有符号扩展被除数 | `cqo` | `cqto` |
| 压栈 | `push rax` | `pushq %rax` |
| 间接调用 | `call rax` | `call *%rax` |
| 间接跳转（内存） | `jmp QWORD PTR [rax]` | `jmp *(%rax)` |
| 条件设置 | `setl al` | `setl %al` |
| 条件传送 | `cmovl rax,rdx` | `cmovlq %rdx,%rax` |
| 标量 double 加法 | `addsd xmm0,xmm1` | `addsd %xmm1,%xmm0` |
| AVX 三操作数加 | `vaddps ymm2,ymm0,ymm1` | `vaddps %ymm1,%ymm0,%ymm2` |

> [!warning] 转换不只是交换两个操作数
> 隐含操作数指令、特殊多操作数指令以及 x87 某些助记符存在额外规则。符号地址、伪指令和重定位也需根据汇编器翻译。不能通过正则表达式统一反转所有逗号分隔字段。

### 1.5 符号与地址：MASM、NASM、GAS 的差别

MASM 中命名数据对象经常可直接作为内存操作数；取地址常见 `lea`、`OFFSET`（具体重定位及位置无关性需依使用场景）。NASM 中 `mov rax,label` 通常表示立即地址，`mov rax,[label]` 表示取内存。NASM 可用 `[rel label]` 明确 RIP 相对寻址。

GAS Intel 模式常用 `[rip+label]` 或 `label[rip]` 表示 RIP 相对内存，取地址用 `lea`。对于裸符号与 `OFFSET FLAT:` 的细节，需要依 GAS 语法判断。实践中用清晰的 LEA 取地址，可减少把地址误作内容的错误。

## 2. 寄存器、数据和寻址

### 2.1 64 位寄存器体系

| 64 位 | 32 位 | 16 位 | 低 8 位 | Windows x64 常见角色 |
|---|---|---|---|---|
| RAX | EAX | AX | AL | 返回值、算术临时值 |
| RBX | EBX | BX | BL | 非易失通用寄存器 |
| RCX | ECX | CX | CL | 第 1 个整数参数、移位量 CL |
| RDX | EDX | DX | DL | 第 2 个整数参数、乘除寄存器 |
| RSI | ESI | SI | SIL | 非易失；串操作源地址 |
| RDI | EDI | DI | DIL | 非易失；串操作目标地址 |
| RBP | EBP | BP | BPL | 非易失，可能用作帧指针 |
| RSP | ESP | SP | SPL | 栈顶指针 |
| R8 | R8D | R8W | R8B | 第 3 个整数参数 |
| R9 | R9D | R9W | R9B | 第 4 个整数参数 |
| R10 | R10D | R10W | R10B | 易失临时寄存器 |
| R11 | R11D | R11W | R11B | 易失临时寄存器 |
| R12—R15 | R12D—R15D | R12W—R15W | R12B—R15B | 非易失通用寄存器 |

CPU 不会自动理解 RCX 是参数寄存器，这是 ABI 给程序规定的用途。RIP 为指令指针，RFLAGS 为标志寄存器；RIP 不能直接作为普通 MOV 的目的寄存器。

### 2.2 子寄存器的值变化

以下是 MASM 风格数值写法：

```asm
mov rax, 1122334455667788h
mov al, 0AAh               ; RAX = 11223344556677AAh
mov ax, 0BBBBh             ; RAX = 112233445566BBBBh
mov eax, 0CCCCDDDDh        ; RAX = 00000000CCCCDDDDh
```

写 EAX 清零高 32 位，写 AL/AX 保留其余位。旧高 8 位 AH、BH、CH、DH 在有 REX 前缀的编码中不可用，不能与 R8B 等新增寄存器任意搭配。

### 2.3 数据大小与 Windows LLP64

Windows x64 中 `int` 和 `long` 通常都为 4 字节，`long long` 和指针为 8 字节。这与 Linux AMD64 的 long=8 不同。

| C 类型 | 大小 | 读取到寄存器示意 |
|---|---:|---|
| unsigned char | 1 | `movzx eax,BYTE PTR [rcx]` |
| signed char | 1 | `movsx eax,BYTE PTR [rcx]` |
| short | 2 | `movsx eax,WORD PTR [rcx]` |
| int / long | 4 | `mov eax,DWORD PTR [rcx]` |
| long long | 8 | `mov rax,QWORD PTR [rcx]` |
| 指针 | 8 | `mov rax,QWORD PTR [rcx]` |

若要求将有符号 int 转成 64 位 long long，需 `movsxd rax,DWORD PTR [rcx]`。MOV 到 EAX 只是得到相同的低 32 位并清高位。

### 2.4 有效地址公式与数组算例

一般形式为 `[base+index*scale+disp]`，scale 只允许 1、2、4、8。设 RCX=数组起点、RDX=下标，int 元素宽 4 字节：

```asm
mov eax, DWORD PTR [rcx+rdx*4]  ; 获取 a[i]
lea rax, [rcx+rdx*4]            ; 获取 &a[i]
```

若下标为有符号 int 并需要用于 64 位地址计算，`movsxd rdx,edx` 可保留符号。RSP 不能作为常规 SIB 变址寄存器；R12 可以作为扩展编码中的变址寄存器。RIP 相对寻址不能与一般 SIB 索引同时编码，先 LEA 到通用寄存器后再索引。

### 2.5 小端与数据声明

MASM 的 `DWORD 12345678h` 在内存中通常以 `78 56 34 12` 排列。声明 `QWORD` 分配 8 字节；`BYTE` 分配 1 字节。不要根据十六进制文本长度直接推断内存中字节数，分配宽度由声明/指令决定。

## 3. 常见整数指令：阅读与书写

### 3.1 数据传送、符号扩展

```asm
mov rax, rcx          ; 64 位复制
mov eax, ecx          ; 32 位复制，RAX 高位清零
movsx eax, cl         ; 有符号 8→32 位扩展
movzx eax, cl         ; 无符号 8→32 位扩展
movsxd rax, ecx       ; 有符号 32→64 位扩展
lea rax, [rcx+rdx*4]  ; 计算数值，不解引用
xchg rax, rdx         ; 交换值
```

Intel 的 MOVSX 和 MOVZX 名字本身不带 b/w/l/q 大小后缀，由操作数决定。32→64 零扩展只需写 32 位目标寄存器。

### 3.2 加减和一元算术

| 指令 | 运算结果 | 重要特性 |
|---|---|---|
| `add rax,rbx` | RAX=RAX+RBX | 修改算术条件码 |
| `sub rax,rbx` | RAX=RAX-RBX | CF 对应无符号借位 |
| `adc rax,rbx` | RAX=RAX+RBX+CF | 多字加法 |
| `sbb rax,rbx` | RAX=RAX-RBX-CF | 多字减法 |
| `inc rax` | RAX+1 | 保留 CF |
| `dec rax` | RAX-1 | 保留 CF |
| `neg rax` | -RAX | 操作数非零时 CF=1 |
| `lea rax,[rax+rax*4]` | RAX=5×RAX | 不修改算术条件码 |

例如 RAX=7，RBX=5，`sub rax,rbx` 得到 2。交换两寄存器位置就会计算 5-7，因此从 AT&T 切换时，SUB、CMP 特别容易读反。

### 3.3 MUL 与 IMUL

```asm
mov rax, 9
mov rcx, 7
mul rcx                 ; 无符号完整乘积 RDX:RAX = 63
```

此时 RAX=63、RDX=0。若是 `imul rcx`，则按有符号数执行全宽乘法。双、三操作数 IMUL 只保留低 64 位：

```asm
imul rax, rcx           ; RAX = RAX*RCX
imul rax, rdx, 12       ; RAX = RDX*12
```

单操作数的 MUL/IMUL 可能覆盖 RDX，调用函数时如果 RDX 中存有还需要的参数，应先保存到合适寄存器。例如 Windows 的第二整数参数位于 RDX，执行 MUL 后原参数不一定存在。

### 3.4 DIV、IDIV、CDQ 与 CQO

```asm
mov rax, -29
cqo                     ; 符号扩展 RAX 到 RDX:RAX
mov rcx, 6
idiv rcx                ; RAX=-4，RDX=-5
```

对于无符号 64 位被除数，只需先清零 EDX（同时清零 RDX），再 `div rcx`。32 位有符号除法的准备指令是 `cdq`，不是 `cqo`。

| Intel 助记符 | AT&T 助记符 | 作用 |
|---|---|---|
| CBW | cbtw | AL 符号扩展至 AX |
| CWDE | cwtl | AX 符号扩展至 EAX |
| CDQE | cltq | EAX 符号扩展至 RAX |
| CWD | cwtd | AX 符号扩展至 DX:AX |
| CDQ | cltd | EAX 符号扩展至 EDX:EAX |
| CQO | cqto | RAX 符号扩展至 RDX:RAX |

DIV/IDIV 的商必须放得下结果寄存器，且除数不能为 0。32 位的商、余数分别在 EAX、EDX；64 位在 RAX、RDX。不要使用未定义的算术标志作为成功判断。

### 3.5 掩码、位测试与移位

```asm
and eax, 0FFh          ; 保留低 8 位
or eax, 8              ; 设置第 3 位
xor eax, 8             ; 翻转第 3 位
not eax                ; 32 位逐位取反
shl rax, 2             ; 64 位左移
shr rax, 1             ; 64 位逻辑右移
sar rax, 1             ; 64 位算术右移
rol eax, 8             ; 32 位循环左移 8 位
```

`test eax,8` 检查 EAX 的第 3 位，EAX 自身不变。`bt rax,3` 将第 3 位送 CF。`bts/btr/btc` 还会修改目标位。可变移位通常使用 CL，`shl rax,cl`；BMI2 等扩展提供不同寄存器用法，不能把它们混同于基本 SHL。

### 3.6 常量编码与大立即数

x86-64 不是所有指令都支持任意 64 位立即数。例如 `add rax,100000000h` 无法用普通 ADD 的立即数编码表达该常量；可先将它装入 R10 再执行 `add rax,r10`。

64 位内存立即数 MOV 常见编码也只允许有符号 32 位立即数扩展，所以要存储任意 64 位常量时应先加载寄存器，再写 QWORD 内存。

## 4. 条件码、分支与循环

### 4.1 CMP 的顺序

```asm
cmp eax, ecx           ; 内部按 EAX-ECX 设置标志
jg greater             ; 有符号 EAX > ECX
```

CMP 只设置标志，不修改 EAX、ECX。相同的机器位模式有不同的比较含义：若 EAX=FFFFFFFFh，ECX=1，则按有符号 EAX=-1，按无符号 EAX=4294967295。

| 关系 | 有符号跳转 | 无符号跳转 | 主要标志条件 |
|---|---|---|---|
| 等于 | JE/JZ | JE/JZ | ZF=1 |
| 不等于 | JNE/JNZ | JNE/JNZ | ZF=0 |
| 小于 | JL | JB | SF≠OF / CF=1 |
| 小于等于 | JLE | JBE | ZF=1 或 SF≠OF / CF=1 或 ZF=1 |
| 大于 | JG | JA | ZF=0 且 SF=OF / ZF=0 且 CF=0 |
| 大于等于 | JGE | JAE | SF=OF / CF=0 |

CF 表示无符号进位或借位，OF 表示有符号溢出，ZF 说明结果是否为零，SF 是结果符号位。逻辑 TEST 的 CF/OF 为 0，不能借此恢复上一条 CMP 的比较信息。

### 4.2 Windows x64 叶子函数：max2

假设 C 声明为 `long long max2(long long a,long long b);`。Windows x64 的两个整数参数分别位于 RCX、RDX。

```asm
.code
PUBLIC max2
max2 PROC
    mov rax, rcx       ; 暂定第一个参数较大
    cmp rax, rdx       ; 比较 a 和 b
    jge max2_done
    mov rax, rdx       ; b 更大则更新
max2_done:
    ret
max2 ENDP
END
```

这是 MASM 源文件的完整形态。也可把分支改为 `cmovl rax,rdx`，前提是读取源操作数安全。这里没有使用需要恢复的非易失寄存器，也没有调整 RSP 或调用其他函数。

### 4.3 SETcc 与布尔结果

```asm
cmp ecx, edx
setl al                 ; 有符号 int a<b 时 AL=1
movzx eax, al           ; 得到完整的 int 返回值 0 或 1
ret
```

仅执行 SETL 不会清理 EAX 的其他位。此例中 int 参数的比较使用 ECX、EDX；若为 64 位整数才应改用 RCX、RDX。

### 4.4 计数循环与数组累加

函数签名 `long long sum_ints(const int *p, unsigned long long n);`。在 Microsoft x64 ABI 下，p 在 RCX，n 在 RDX。每个 int 读取 4 字节并符号扩展为 64 位再累加。

```asm
.code
PUBLIC sum_ints
sum_ints PROC
    xor eax, eax                     ; sum = 0
    test rdx, rdx                    ; n == 0?
    jz sum_done
sum_loop:
    movsxd r8, DWORD PTR [rcx]       ; 读取并扩展当前 int
    add rax, r8
    add rcx, 4                      ; 移动到下一元素
    dec rdx
    jnz sum_loop
sum_done:
    ret
sum_ints ENDP
END
```

对于 {3,-5,10}，返回 8。无符号下标或长度也不代表元素无符号；元素类型决定 MOVSX/MOVZX 选择。本例假定全部访问有效且累加不发生有符号 64 位溢出。零长度直接返回，不读取 p。

### 4.5 条件跳转的读题方法

先找到设置标志的指令，确定比较宽度，再写出“目的减源”的表达式，最后把跳转条件翻译为 C 关系。不要先看跳转标签名称猜逻辑：标签名可能是优化器自动生成的，也可能被重命名。

常见 `test eax,eax; je label` 表示检查零；`cmp eax,5; ja label` 按无符号判断大于 5。后者可同时排除许多负的 int（解释成很大的无符号数），常见于数组下标范围检查和 switch 索引检查。

## 5. Microsoft x64 ABI（Windows 核心）

### 5.1 四个参数位置

Windows x64 默认调用约定使用前四个参数位置。每个位置根据参数类型使用相应整数或浮点寄存器。

| 参数位置 | 整数/指针 | float/double |
|---:|---|---|
| 1 | RCX | XMM0 |
| 2 | RDX | XMM1 |
| 3 | R8 | XMM2 |
| 4 | R9 | XMM3 |
| 5 及以后 | 按 ABI 放入栈参数区 | 按 ABI 放入栈参数区 |

例如 `double f(int a,double b,int c,double d)`：a 在 ECX，b 在 XMM1，c 在 R8D，d 在 XMM3。不是分别从整数和浮点寄存器的头部连续分配。第 10 册的 System V 规则恰好不同：它一般独立分配整数和向量寄存器。

普通整数/指针返回在 RAX（窄整数按相应低位），float/double 在 XMM0。聚合类型、`__vectorcall`、特殊返回类型另有规则；不要把这里的表当成所有函数签名的完整分类算法。

### 5.2 易失与非易失寄存器

| 类别 | Microsoft x64 默认 ABI |
|---|---|
| 易失整数寄存器 | RAX、RCX、RDX、R8、R9、R10、R11 |
| 非易失整数寄存器 | RBX、RBP、RDI、RSI、RSP、R12—R15 |
| 易失 XMM | XMM0—XMM5 |
| 非易失 XMM | XMM6—XMM15 的低 128 位 |

YMM/ZMM 的上部有额外的易失性规则，不能因为 XMM6 非易失，就假定整个 YMM6/ZMM6 都要原样保留或自动保留。MS x64 对 MXCSR 及浮点状态也有 ABI 要求。普通函数边界应保持 DF 清零。

这张表的用途：如果一个函数需要临时使用 RBX，必须保存并恢复；若用 R10 临时运算，一般不要求恢复，但调用其他函数后 R10 的旧值可能已丢失。

### 5.3 Shadow space（home space / 影子空间）

Windows x64 调用者必须为被调用函数预留 32 字节的参数 home space，即使实际参数不到四个。被调用者可以在这四个槽位保存寄存器参数或作符合 ABI 的临时使用；调用者不能假定其中原值在 call 后仍保留。

在普通函数入口（尚未改变 RSP）时：

```text
较高地址
[RSP+48]   第 6 参数槽（若有）
[RSP+40]   第 5 参数槽（若有）
[RSP+32]   第 4 home 槽
[RSP+24]   第 3 home 槽
[RSP+16]   第 2 home 槽
[RSP+8]    第 1 home 槽
[RSP]      返回地址
较低地址
```

home 槽中不保证已保存寄存器参数。只有显式存入后才能将其视为参数值。第五个普通整数参数位于 `[rsp+40]`；不要套用 Linux SysV 的第七参数 `[rsp+8]`。

### 5.4 16 字节对齐和 `sub rsp,40`

普通调用入口 RSP 模 16 等于 8（CALL 已压入返回地址）。一个没有额外保存寄存器、只需要调用另一函数且无栈上传递参数的函数，可以 `sub rsp,40`：32 字节用于 home space，再加 8 字节用于对齐。

```text
函数入口：RSP % 16 = 8
sub rsp,40 后：RSP % 16 = 0
call target：target 入口 RSP % 16 = 8
返回后 add rsp,40：恢复入口栈指针
ret：弹出返回地址
```

40 是十进制，即 28h。它不是所有函数固定的栈分配大小。若已经 push 非易失寄存器，或还需为第五个参数和局部变量预留空间，应重新计算布局。普通非叶子函数需要符合 Windows 的序言、尾声及 unwind 规则。

### 5.5 Windows 没有 SysV 红区

Windows 用户态 ABI 不提供 SysV 的 RSP 以下 128 字节 red zone。RSP 以下未显式分配的区域不能当成本函数稳定的局部空间。尤其不能在不调整 RSP 的情况下，直接照搬 Linux 编译器使用负 RSP 偏移的红区代码。

### 5.6 五参数函数的完整示例

C 签名：`long long sum5(long long a,long long b,long long c,long long d,long long e);`。

```asm
.code
PUBLIC sum5
sum5 PROC
    mov rax, rcx                   ; a
    add rax, rdx                   ; +b
    add rax, r8                    ; +c
    add rax, r9                    ; +d
    add rax, QWORD PTR [rsp+40]    ; +e（第五参数）
    ret
sum5 ENDP
END
```

`sum5(1,2,3,4,5)` 返回 15。此函数是简单叶子函数，无非易失寄存器修改、无额外栈分配；不需要为自己再分配一份 home space。它的调用者已经负责分配该区域。

### 5.7 混合浮点参数实际分配

函数 `double scale_mix(int a,double x,int b)` 返回 `x*(a+b)`。Windows 上 a 在 ECX，x 在 XMM1，b 在 R8D；需将整型转成浮点数。

```asm
.code
PUBLIC scale_mix
scale_mix PROC
    cvtsi2sd xmm0, ecx      ; a 转 double
    cvtsi2sd xmm2, r8d      ; b 转 double
    addsd xmm0, xmm2
    mulsd xmm0, xmm1        ; 乘 x
    ret
scale_mix ENDP
END
```

例：a=2，x=1.5，b=4，返回 9。这里先分别将 int 转 double，再相加，避免 int 加法在大输入时溢出。若目标源码要求先进行 int 运算，语义应另行保证。

### 5.8 可变参数函数的不同规则

Windows x64 的 varargs/unprototyped 调用中，对前四个位置的浮点参数，ABI 要求值同时位于对应的整数寄存器与 XMM 寄存器。普通具备明确原型的非可变参数函数不需要这种复制。不要使用 SysV 的 AL 计数规则替代 Windows 的参数复制规则。

直接调用 printf 等可变参数函数时，还要考虑 C 默认参数提升、格式字符串和栈空间。初学者宜先通过 C 驱动程序调用汇编函数，使 printf 的复杂调用由编译器负责。

## 6. MASM 语法、完整工程与调试

### 6.1 MASM 的文件组织

```asm
.data
counter DWORD 7                 ; 已初始化 32 位数据
.const
message BYTE "Hello", 0         ; 只读 NUL 结尾字符串
.data?
buffer BYTE 32 DUP (?)          ; 保留 32 字节未初始化存储
.code
PUBLIC read_counter
read_counter PROC
    mov eax, counter            ; 读取 DWORD 变量
    ret
read_counter ENDP
END
```

`.data`、`.const`、`.data?`、`.code` 描述节，`PUBLIC` 导出符号，`PROC`/`ENDP` 标识过程范围，`END` 结束汇编模块。标签和数据声明并不会在运行时像 C 语句那样执行。

数据声明支持 BYTE、WORD、DWORD、QWORD 等；`DUP` 可重复初始化或保留元素。与 `.bss` 类似，未初始化存储通常不在文件中保存等量初始化内容，具体由对象格式和链接器决定。

### 6.2 从命令行构建 C + MASM 工程

保存为 `add_win.asm`：

```asm
.code
PUBLIC add_win
add_win PROC
    lea rax, [rcx+rdx]        ; long long a+b
    ret
add_win ENDP
END
```

保存为 `main.c`：

```c
#include <stdio.h>

long long add_win(long long a, long long b); // 声明汇编函数

int main(void)
{
    printf("%lld\n", add_win(12, 30)); // 42
    return 0;
}
```

在 x64 Native Tools Command Prompt 中执行：

```bat
ml64 /nologo /c /Zi /Foadd_win.obj add_win.asm
cl /nologo /Zi /Od main.c add_win.obj /Fedemo.exe
demo.exe
dumpbin /headers demo.exe
dumpbin /disasm add_win.obj
```

`/c` 仅汇编生成目标文件；`/Zi` 生成调试信息；`/Fo` 指定对象文件；`/Fe` 指定可执行文件。CL 负责编译 C 并调用链接器，因此 C 运行时由正常构建流程处理。

如果使用 C++，声明需保持 C 链接名：`extern "C" long long add_win(long long a,long long b);`。不是在汇编函数中写 `extern "C"`。

### 6.3 在 Visual Studio 工程中使用 MASM

1. 创建 C/C++ 控制台项目，选择 x64 目标平台。
2. 在项目的 Build Dependencies / Build Customizations 中启用 MASM（界面名称随版本和语言变化）。
3. 添加 `add_win.asm`，确保该文件的 Item Type 为 Microsoft Macro Assembler，未被排除构建。
4. 添加 C/C++ 调用文件，确认外部函数声明与汇编符号一致。
5. 生成、运行，在函数入口设置断点，查看 Registers、Disassembly 和 Memory 窗口。

如果只将 `.asm` 添加为普通文本文件而未启用构建规则，链接器会报未解析外部符号。若平台选成 Win32 而对象是 x64，会出现机器类型冲突。

### 6.4 非叶子函数和 Windows unwind（重要）

当函数分配栈、调用其他函数或修改非易失寄存器时，需要描述符合 ABI 的序言和尾声，以便 Windows 异常处理及栈回溯正确工作。

以下例子调用一个 C 函数 `long long twice_win(long long x)`，实现 `twice_win(a)+b`。用 RBX 保存第二参数，必须恢复旧 RBX。使用传统 MASM FRAME/unwind 指示（不依赖实验性新版扩展）。

```asm
EXTERN twice_win:PROC
.code
PUBLIC twice_plus_win
twice_plus_win PROC FRAME
    push rbx                   ; 保存非易失 RBX；此时 RSP 已对齐
    .pushreg rbx               ; 描述实际 push 的展开信息
    sub rsp, 32                ; 给被调用函数分配 home space
    .allocstack 32             ; 描述实际栈分配
    .endprolog                 ; 序言结束
    mov rbx, rdx               ; 保存 b
    call twice_win             ; a 在 RCX，返回 RAX
    add rax, rbx               ; +b
    add rsp, 32                ; 回收 home space
    pop rbx                    ; 恢复旧 RBX
    ret
twice_plus_win ENDP
END
```

入口 RSP%16=8；push RBX 后变为 0；减去 32 仍为 0。因此 call 前满足对齐，且 home space 已分配。`.pushreg`、`.allocstack` 等是描述性指示，不会替你生成对应的 PUSH/SUB 指令；实际指令与展开信息必须匹配。

C 测试文件可定义 `long long twice_win(long long x) { return x*2; }`，声明 `long long twice_plus_win(long long a,long long b);`，用小数值测试。`twice_plus_win(8,5)` 应返回 21。这里同样要求算术结果可表示。

### 6.5 调用另一个五参数函数：栈参数的放置

调用者执行 CALL 前，home space 起于当前 RSP，下一普通栈参数从 `[rsp+32]` 开始；CALL 压入返回地址后，被调用者看到同一个第五参数位于入口 `[rsp+40]`。

在一个未额外 push 的普通函数中，分配 40 字节可同时满足 32 字节 home space、8 字节第五参数及 16 字节对齐。若再有第六参数或局部变量，应扩大分配，并重新计算对齐。

> [!important] 牢记两个视角
> 调用者在 call 前写 `[rsp+32]`，被调用者在入口读 `[rsp+40]`。两者指向同一个槽位，但它们的 RSP 差了 CALL 压入的 8 字节返回地址。

### 6.6 Windows API、C 库和链接

Windows 用户程序通常通过公开 Win32 API 或 C 运行时执行文件、控制台、进程等操作，不直接套用 Linux `syscall` 编号。调用 API 需要使用正确的函数原型、ABI 和导入库，并为普通调用分配 home space。Windows 内部系统服务编号不是稳定的应用程序接口。

初学实践优先用 C 做输入输出、内存分配等工作，用独立 MASM 函数实现算法。这样可以清楚区分 CPU 指令、调用约定和操作系统服务，而不是为了打印字符串写出庞杂的汇编框架。

### 6.7 PE/COFF、符号与反汇编

```bat
dumpbin /headers add_win.obj
dumpbin /symbols add_win.obj
dumpbin /disasm add_win.obj
dumpbin /imports demo.exe
dumpbin /headers demo.exe
```

COFF `.obj` 是可重定位对象，链接器将符号解析并生成 PE `.exe` 或 `.dll`。常见 PE 节包括 `.text`、`.rdata`、`.data`；`.pdata` 与 `.xdata` 与 x64 函数表、展开信息有关。导入表用于描述外部 DLL 符号，动态加载与重定位规则不同于 ELF 的 GOT/PLT。

运行时模块可能因 ASLR 载入不同基址，因此反汇编的文件地址与调试器中的运行地址不一定相同。调试时要结合实际模块加载信息和符号。

## 7. NASM：跨平台 Intel 风格的实践

### 7.1 基本语法

```asm
section .data
counter: dd 7                 ; 4 字节初始化数据
section .bss
buffer: resb 32               ; 保留 32 字节
section .text
global read_counter
read_counter:
    mov eax, [rel counter]    ; 64 位模式下 RIP 相对访问
    ret
```

NASM 的 `db/dw/dd/dq` 分别定义 1/2/4/8 字节数据，`resb/resw/resd/resq` 保留对应单位存储。`global` 导出符号，`extern` 声明外部符号。NASM 不使用 MASM 的 PROC/ENDP 作为普通过程定义，也通常不写 `PTR`。

### 7.2 Linux 纯汇编：输出字符串

保存为 `hello_nasm.asm`：

```asm
bits 64
section .rodata
message: db "Hello, NASM!", 10
message_len equ $-message

section .text
global _start
_start:
    mov eax, 1                  ; Linux x86-64 write
    mov edi, 1                  ; 标准输出
    lea rsi, [rel message]      ; 消息地址
    mov edx, message_len        ; 消息长度
    syscall
    mov eax, 60                 ; exit
    xor edi, edi                ; 状态 0
    syscall
section .note.GNU-stack noalloc noexec nowrite progbits
```

```bash
nasm -f elf64 -g -F dwarf hello_nasm.asm -o hello_nasm.o
ld -m elf_x86_64 hello_nasm.o -o hello_nasm
./hello_nasm
```

`-f elf64` 选择对象格式；`bits 64` 选择代码模式，不能单凭 bits 指示得到正确的操作系统文件。该例不处理 write 短写或失败，适用于学习。NASM 的 `equ` 定义汇编时常量，`$` 表示当前位置；不同于 AT&T 立即数前缀。

### 7.3 Linux SysV ABI 下的 NASM 函数

保存为 `add_linux.asm`，C 签名为 `long add_linux(long a,long b);`。

```asm
bits 64
section .text
global add_linux
add_linux:
    lea rax, [rdi+rsi]         ; Linux：前两整数参数 RDI、RSI
    ret
section .note.GNU-stack noalloc noexec nowrite progbits
```

```bash
nasm -f elf64 add_linux.asm -o add_linux.o
gcc main_linux.c add_linux.o -o demo_linux
```

main_linux.c 应声明上述函数并提供 main。它与 Windows 的 `lea rax,[rcx+rdx]` 只差参数寄存器，但这是 ABI 差异，不是 Intel 和 AT&T 差异。

### 7.4 Windows 下使用 NASM Win64 对象

对于简单叶子函数，NASM 也能生成 Microsoft x64 COFF 对象：

```asm
bits 64
section .text
global add_win
add_win:
    lea rax, [rcx+rdx]         ; Windows 参数寄存器
    ret
```

在安装 NASM 和 MSVC 工具链的环境中：

```bat
nasm -f win64 add_win_nasm.asm -o add_win.obj
cl /nologo main.c add_win.obj /Fedemo.exe
```

这里的 main.c 使用第 6 节的声明。对于复杂非叶子函数，应按 Windows x64 的要求生成正确的 `.pdata/.xdata` 展开信息，不能假定 NASM 自动补全与 MASM PROC FRAME 相同的信息；初学者可在 Windows 优先选 MASM。

### 7.5 常见方言对照

| 目的 | MASM | NASM | GAS Intel |
|---|---|---|---|
| 代码节 | `.code` | `section .text` | `.text` |
| 导出符号 | `PUBLIC f` | `global f` | `.globl f` |
| 声明外部符号 | `EXTERN f:PROC` | `extern f` | `.extern f`（未定义符号引用常可直接使用） |
| 32 位数据 | `DWORD 7` | `dd 7` | `.long 7` |
| 64 位数据 | `QWORD 7` | `dq 7` | `.quad 7` |
| NUL 结尾字符串 | `BYTE "hi",0` | `db "hi",0` | `.asciz "hi"` |
| 注释 | `;` | `;` | `#`（常用） |
| 宽度指定 | `DWORD PTR [rax]` | `dword [rax]` | `DWORD PTR [rax]` |

## 8. GNU Assembler 的 Intel 模式

### 8.1 将 Intel 风格写入 GAS 文件

保存为 `mul_add_gas.s`，Linux SysV ABI，C 声明为 `long mul_add_gas(long a,long b,long c);`。

```asm
.intel_syntax noprefix
.text
.globl mul_add_gas
.type mul_add_gas, @function
mul_add_gas:
    mov rax, rdi          # a
    imul rax, rsi         # a*b
    add rax, rdx          # +c
    ret
.size mul_add_gas, .-mul_add_gas
.section .note.GNU-stack,"",@progbits
```

```bash
gcc -c mul_add_gas.s -o mul_add_gas.o
objdump -d -M intel mul_add_gas.o
objdump -d -M att mul_add_gas.o
```

两个反汇编命令处理同一 `.o`，机器字节保持相同。`.intel_syntax noprefix` 仅选择 GAS 的语法，不改变目标平台和 ABI。可用 `.att_syntax prefix` 返回 AT&T 模式。

### 8.2 C 生成 Intel 风格的汇编

```c
int max_int(int a, int b)
{
    return a > b ? a : b; // 返回较大的整数
}
```

```bash
gcc -O0 -masm=intel -S max.c -o max_O0.s
gcc -O2 -masm=intel -S max.c -o max_O2.s
```

在 Linux x86-64 下可能出现 `cmp edi,esi` 与 `cmovl eax,esi`（具体序列由编译器决定），Windows x64 MSVC 则通常从 ECX、EDX 读取参数。不能仅凭 Intel 语法就把 Linux 编译输出认成 Windows 的程序调用约定。

### 8.3 从 32 位课程语法迁移到 64 位 Intel

课件常见 `movl 8(%ebp),%eax` 对应 Intel `mov eax,DWORD PTR [ebp+8]`。这是 32 位有帧指针函数的读取参数写法。在 Windows x64 中，第一个普通 int 参数通常已经在 ECX；如果编译器将它保存到栈上，栈偏移也由实际生成代码决定。

将课件的 IA-32 汇编迁移为 Windows x64，必须分别处理以下问题：指令位宽、寄存器传参、栈对齐与 home space、指针大小、类型布局、对象文件格式，以及汇编器伪指令。不是把百分号删掉、寄存器首字母 E 换成 R 就完成了移植。

## 9. 浮点、向量与 Windows ABI

### 9.1 标量浮点函数

在 Windows x64 ABI 中，`double add_double(double a,double b)` 的 a、b 分别在 XMM0、XMM1，返回值在 XMM0。

```asm
.code
PUBLIC add_double
add_double PROC
    addsd xmm0, xmm1         ; 低 64 位 double 相加
    ret
add_double ENDP
END
```

`addss` 对 float 运算，`addsd` 对 double 运算。XMM 寄存器宽度为 128 位，不等于每次标量运算都使用全部 128 位。浮点数位模式不是整数值，不能直接用整数 ADD 替代浮点 ADDSD。

### 9.2 常见标量浮点指令

| 指令 | 作用 |
|---|---|
| MOVSS / MOVSD | 单精度/双精度标量传送 |
| ADDSS / ADDSD | 标量加法 |
| SUBSS / SUBSD | 标量减法 |
| MULSS / MULSD | 标量乘法 |
| DIVSS / DIVSD | 标量除法 |
| SQRTSS / SQRTSD | 标量平方根 |
| CVTSI2SS / CVTSI2SD | 有符号整数转浮点 |
| CVTTSS2SI / CVTTSD2SI | 浮点向零截断转有符号整数 |
| CVTSS2SD / CVTSD2SS | 单精度与双精度转换 |
| UCOMISS / UCOMISD | 标量无序浮点比较 |

浮点比较 unordered（NaN 等）时常见 ZF=PF=CF=1；因此不能简单用 JE 判断浮点相等。浮点转整数超出表示范围、NaN 和浮点异常的行为需依指令及控制状态，C 语义还可能是未定义行为。

### 9.3 向量加法：四个 float

C 函数 `void add4_win(const float *a,const float *b,float *out);`。指针在 RCX、RDX、R8，且每个范围至少含 4 个 float。

```asm
.code
PUBLIC add4_win
add4_win PROC
    movups xmm0, XMMWORD PTR [rcx]  ; 读四个 float
    movups xmm1, XMMWORD PTR [rdx]
    addps xmm0, xmm1                ; 四路同时相加
    movups XMMWORD PTR [r8], xmm0    ; 写入四个结果
    ret
add4_win ENDP
END
```

XMM0、XMM1 均为 Windows ABI 易失寄存器，因此无需恢复旧值。MOVUPS 允许普通未对齐内存操作数，但仍要求所有读取和写入的字节有效。若换成 MOVAPS，则需要满足相应对齐条件。

### 9.4 AVX/AVX2/AVX-512（拓展）

`vaddps ymm2,ymm0,ymm1` 采用三操作数形式，目标 YMM2 与两个源分离。YMM 可容纳 8 个 float 或 4 个 double；ZMM 可容纳更多，但使用这些扩展必须检查目标 CPU 和 OS 的向量状态支持。

Windows ABI 规定部分 XMM 寄存器的低 128 位非易失；更宽的上部不能简单套用相同规则。对于实际向量性能优化，优先使用编译器 intrinsics 或可靠库，再结合反汇编和基准测试。

## 10. 机器码、栈与常见优化形态

### 10.1 机器码实例

| 机器字节（示例） | Intel 反汇编 | 解释 |
|---|---|---|
| `89 c8` | `mov eax,ecx` | 32 位寄存器传送 |
| `48 89 c8` | `mov rax,rcx` | REX.W 指定 64 位 |
| `48 01 d0` | `add rax,rdx` | 64 位相加 |
| `31 c0` | `xor eax,eax` | 清零 EAX，同时清高半 RAX |
| `c3` | `ret` | 近返回 |
| `48 83 ec 28` | `sub rsp,28h` | 减 40 字节（十进制） |
| `48 83 c4 28` | `add rsp,28h` | 恢复 40 字节 |

一条指令可能有多个合法编码，具体字节不由文字唯一确定。例如寄存器 MOV 的不同操作码方向可得到相同语义。学习时应根据实际反汇编验证，而非认为每个助记符固定只有一种编码。

### 10.2 常量乘法和地址运算

`lea rax,[rcx+rcx*4]` 计算 5×RCX，不读取内存；常用于乘小常量和地址算术。`lea eax,[rcx+rcx*4]` 则产生低 32 位结果，并清零 RAX 高位。LEA 不修改算术标志，编译器可能在需要保留条件码的地方选择它。

### 10.3 栈帧和局部变量的偏移

假设 Windows 函数入口 RSP=0x1008。执行 `sub rsp,40` 后 RSP=0xFE0。原返回地址仍在 0x1008，即新 RSP+40。原第五参数在 0x1030，即新 RSP+80。此时 RSP%16=0，下一调用所需 home space 可位于 0xFE0 到 0xFFF。

牢记“偏移相对于当前寄存器”，当 RSP 改变时，原对象地址不变，但表示该对象的相对偏移会变化。编译器可能省略帧指针；不能看到 `[rsp+...]` 就默认是某个固定参数。

### 10.4 优化器为什么没有保存每个变量？

优化器可将不逃逸的局部变量一直保留在寄存器中，也可合并表达式、删除不必要的写入，甚至消除整个函数调用。反汇编是程序实际机器级实现，不是 C 源程序的逐行记录。通过汇编可以推断行为，但往往不能唯一确定原始变量名、原始控制结构或类型定义。

### 10.5 函数指针和间接调用

Intel `call rax` 调用寄存器内的地址，`call QWORD PTR [rax]` 则先从内存读取函数地址再调用。C/C++ 函数指针、虚函数表及动态链接都可能产生间接调用。需要保证目标地址有效，且真实函数签名与调用约定匹配。

## 11. Windows 和 Linux 的调试方法

### 11.1 Visual Studio 调试窗口

在带 `/Zi` 调试信息的程序中，设置 C 调用点或汇编函数断点，进入调试模式。使用 Debug → Windows（调试→窗口）中的 Disassembly、Registers、Memory、Call Stack 等视图（菜单命名随版本/语言变化）。

逐条调试时，应确认是指令级步进而不是源代码行级步进。观察每次 MOV 的源和目的、每次 PUSH/SUB 后的 RSP 以及 CMP 后的标志。寄存器窗口的表示格式可以是十六进制；解释有符号数时按实际位宽重新计算。

### 11.2 WinDbg 常用命令（拓展）

| 命令 | 用途 |
|---|---|
| `r` | 显示当前寄存器 |
| `r rax` | 查看 RAX |
| `u @rip L10` | 从 RIP 开始反汇编指定数量的指令 |
| `db @rsp L20` | 逐字节查看栈附近内存（调试器数值基数需注意） |
| `dq @rsp L5` | 按 8 字节显示内存 |
| `k` / `kb` | 查看调用栈 |
| `lm` | 已加载模块 |
| `bp 模块名!符号名` | 在已解析符号处设断点（替换实际名称） |
| `t` | 单步进入 |
| `p` | 单步越过 |
| `g` | 继续运行 |

调试器命令中的 `@rip` 与汇编指令本身的 RIP 语法不是同一体系。Windbg 的数字基数、符号解析、线程上下文和异常状态均可能影响输出。只在自己的学习程序中练习，避免对未知系统进程随意执行修改操作。

### 11.3 Linux GDB 以 Intel 格式显示

```bash
gdb ./demo_linux
```

```gdb
set disassembly-flavor intel
break add_linux
run
disassemble /r add_linux
info registers rdi rsi rax rsp
x/4gx $rsp
si
p/x $rax
finish
```

GDB 切换显示语法后，调试器表达式仍然用 `$rax`。例如 `x/gx $rsp+8` 与 Intel 汇编 `[rsp+8]` 不是可以在两个环境中直接互换的文本。

### 11.4 常见错误排查

| 现象 | 优先检查 |
|---|---|
| ml64 不是内部或外部命令 | 工具链安装和 x64 开发者命令提示符 |
| 汇编器报告 operand size mismatch | 指令支持的操作数组合、是否缺少大小说明 |
| LNK2019 等未解析外部符号 | PUBLIC、C/C++ 链接名、ASM 是否参与构建 |
| x86 与 x64 对象机器类型不一致 | 项目平台、汇编器、目标格式和链接器选项 |
| 调用后寄存器值意外变化 | 是否依赖了易失寄存器旧值 |
| 调用库函数时崩溃 | 栈对齐、home space、参数类型及指针有效性 |
| 调用栈异常或异常展开失败 | 非易失保存、栈平衡、unwind 数据 |
| C 返回值错了但汇编中计算看似正确 | EAX/RAX 返回位宽、浮点返回 XMM0、ABI |
| Linux 代码迁移 Windows 后参数混乱 | RDI/RSI 和 RCX/RDX 规则、LP64/LLP64 |

## 12. 跨平台 ABI 对照与完整移植算例

### 12.1 Windows x64 与 Linux SysV AMD64

| 对比 | Windows x64 | Linux SysV AMD64 |
|---|---|---|
| 普通整数/指针参数 | RCX、RDX、R8、R9 | RDI、RSI、RDX、RCX、R8、R9 |
| 普通浮点寄存器 | 按前 4 个参数位置 XMM0—XMM3 | 常规 SSE 类参数独立分配 XMM0—XMM7 |
| 调用者预留空间 | 32 字节 home space | 无固定 home space |
| 普通 call 前栈对齐 | 16 字节 | 16 字节（特殊情况可能更高） |
| 用户态 red zone | 无 | RSP 以下 128 字节 |
| RDI、RSI | 非易失 | 易失 |
| XMM6—XMM15 低 128 位 | 非易失 | 易失 |
| C long | 32 位 | 64 位 |
| 普通整数返回 | RAX | RAX |
| float/double 返回 | XMM0 | XMM0 |
| 目标格式 | PE/COFF | ELF64 |
| 可变参数 | 浮点位置需按规则复制到对应整数寄存器 | AL 表示向量参数寄存器使用数的上界 |

### 12.2 同一函数的三种形式

函数 `long long f(long long a,long long b,long long c)`，计算 `a*5+b-c`，假定数学结果及 C 中间值可表示。

Windows MASM（Intel）：

```asm
.code
PUBLIC f
f PROC
    lea rax, [rcx+rcx*4]   ; a*5
    add rax, rdx           ; +b
    sub rax, r8            ; -c
    ret
f ENDP
END
```

Linux GAS（Intel）：

```asm
.intel_syntax noprefix
.text
.globl f
.type f,@function
f:
    lea rax, [rdi+rdi*4]   # a*5
    add rax, rsi           # +b
    sub rax, rdx           # -c
    ret
.size f, .-f
.section .note.GNU-stack,"",@progbits
```

Linux GAS（AT&T）：

```asm
.text
.globl f
.type f,@function
f:
    leaq (%rdi,%rdi,4), %rax  # a*5
    addq %rsi, %rax           # +b
    subq %rdx, %rax           # -c
    ret
.size f, .-f
.section .note.GNU-stack,"",@progbits
```

三者均应使 `f(3,8,2)` 返回 21。两份 Linux 代码只是语法不同，Windows 代码则使用不同 ABI 和汇编器指示。每个项目只选择一个 f 实现，否则链接时会出现重复符号。

### 12.3 不同系统的 C 结构体布局

考虑：

```c
struct Record
{
    long count;
    int flag;
    void *next;
};
```

常见默认布局：Windows LLP64 的 count、flag、next 偏移分别为 0、4、8，总大小 16；Linux LP64 的偏移分别为 0、8、16，总大小 24。原因是 long 宽度不同，以及指针对齐填充。

因此移植结构体访问代码时，不能只换参数寄存器，还要按目标编译器用 `offsetof`、`sizeof` 等检查字段偏移。跨平台文件或网络协议更不应直接写入 C 结构体的内存副本而假设所有系统布局一致。

## 13. 进阶专题：系统与底层编程的边界

### 13.1 原子操作与多线程

Intel 的 LOCK XADD、LOCK CMPXCHG 等可实现原子读改写，普通内存读写不保证组成的多步骤操作不可分割。C/C++ 线程之间的共享访问必须遵循语言内存模型；不能仅依靠 x86 的硬件内存排序特性为普通数据竞争辩护。

在 Windows 开发中可使用 C++ `std::atomic`、C 原子接口（取决于编译器支持）或 Microsoft 提供的 Interlocked 接口与 intrinsics。让编译器处理寄存器、屏障与可移植的语义，再观察其生成代码。

### 13.2 特权指令、CPU 特征与平台相关性

CPUID 可用于获取部分 CPU 功能信息；访问控制寄存器、管理中断等属于特权场景，普通 Windows 用户程序不能任意执行。AVX 等扩展还要求操作系统能够保存相应状态。开发中应按处理器手册及操作系统公开接口使用，不要将特权指令当成普通算法指令。

### 13.3 调用约定与安全检查

现代编译器可能生成栈保护检查、控制流保护、异常展开、栈探测等代码。Windows 大栈分配可能需要按规定执行栈探测；手写大型栈帧、异常处理或跨 ABI 调用属于高级主题。初学时优先写简单叶子函数，逐步学习正规序言和展开元数据，不应通过关闭安全特性让错误的代码勉强运行。

## 14. 自测题与完整答案

### 14.1 语法转换题

将 `movl 12(%ebp,%ecx,4),%eax` 转为 Intel：

```asm
mov eax, DWORD PTR [ebp+ecx*4+12]
```

这是使用 32 位地址寄存器的表达式，常出现在 IA-32 语境。64 位模式下若地址寄存器改成 RBP/RCX，地址大小和含义随之改变，不能忽略这种差异。

### 14.2 比较宽度题

RAX=0x00000000FFFFFFFF。执行 `cmp eax,1; jl label` 会跳转，因为按 32 位有符号解释 EAX=-1；执行 `cmp rax,1; jl label` 不跳转，因为按 64 位有符号解释 RAX=4294967295。即使在 64 位系统里，也要先看指令操作数宽度。

### 14.3 第五参数偏移题

Windows 普通函数入口执行 `push rbx` 后，第五个整数参数位于 `[rsp+48]`。入口原偏移为 +40，push 使 RSP 减 8，故新偏移为 +48。继续 `sub rsp,32` 后偏移为 +80。

### 14.4 参数类型分配题

函数 `int g(double a,int b,double c,int d)`：Windows x64 中 a=XMM0，b=EDX，c=XMM2，d=R9D。Linux SysV 中 a=XMM0，b=EDI，c=XMM1，d=ESI。虽然函数源代码相同，参数分配并不相同。

### 14.5 读取 64 位除法题

```asm
mov rax, rcx
cqo
idiv r8
mov rax, rdx
ret
```

Windows x64 上 RCX 为第一整数参数，R8 为第三整数参数；代码以第一个数除以第三个数，返回余数。第二参数原位于 RDX，但被 CQO 覆盖。这并非两参数的 `%` 函数（除数如果在 RDX，还需提前保存到其他易失寄存器）。

### 14.6 实践函数：返回两个 int 的余数

```asm
.code
PUBLIC rem_win
rem_win PROC
    mov r8d, edx       ; 先保存 b，CDQ 会覆盖 EDX
    mov eax, ecx       ; a
    cdq                ; EDX:EAX = 符号扩展后的 a
    idiv r8d           ; EAX=商，EDX=余数
    mov eax, edx       ; 返回余数
    ret
rem_win ENDP
END
```

C 签名 `int rem_win(int a,int b);`。例如 rem_win(-17,5)=-2，rem_win(17,5)=2。前提是 b 非零且商可表示。该例说明 ABI 参数寄存器与 CPU 隐含寄存器可能冲突，不能直接照搬数学式。

### 14.7 函数调用检查题

某 Windows 函数入口直接 `call target`，既没分配 home space，也未处理对齐。即使 target 某次运行没有崩溃，这段代码仍不符合普通调用规则。若无其他栈调整和额外参数，一个常见修复是用符合 unwind 规则的序言分配 40 字节、call、恢复 40 字节再 ret。不能只加 `sub rsp,8` 后就认定满足 Windows ABI。

## 15. 官方文档与继续学习

- Microsoft x64 调用约定：https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention
- Microsoft x64 栈使用：https://learn.microsoft.com/en-us/cpp/build/stack-usage
- MASM for x64：https://learn.microsoft.com/en-us/cpp/assembler/masm/masm-for-x64-ml64-exe
- Microsoft x64 异常处理与 unwind：https://learn.microsoft.com/en-us/cpp/build/exception-handling-x64
- MASM 参考：https://learn.microsoft.com/en-us/cpp/assembler/masm/microsoft-macro-assembler-reference
- PE/COFF 规范：https://learn.microsoft.com/en-us/windows/win32/debug/pe-format
- NASM 官方文档：https://www.nasm.us/docs.html
- GNU Assembler：https://sourceware.org/binutils/docs/as/
- Intel SDM：https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
- Linux AMD64 psABI：https://gitlab.com/x86-psABIs/x86-64-ABI

本册为常用 Intel 语法及 Windows/Linux 用户态开发教程，不是 Intel SDM 的全指令逐条转录。三册掌握后，可按需学习更深入的向量指令、编译原理、操作系统、硬件数据通路等内容，而不必把相同 ISA 的两种文本语法当成完全不同的语言学习。

> [!note] 编写与验证范围
> 本次校验：GNU Intel 模式的 `mul_add_gas` 与跨平台算例的 Linux `f` 已汇编并运行，后者的 AT&T 与 Intel 两种实现生成完全相同的 `.text` 字节。`max2`、`sum_ints`、`sum5`、`scale_mix`、`add_win`、`twice_plus_win`、`add_double`、`add4_win`、`rem_win` 及 Windows 版 `f` 的实际指令主体转换为 GAS Intel 格式后，经 Linux GCC `ms_abi` 调用验证，计算结果均符合预期。这不等同于原生 Windows MASM 汇编、PE 链接、异常展开与调试测试；当前环境没有 `ml64`、NASM 或 Windows 运行时，未执行这些原生工具链实验。
