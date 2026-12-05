# 09 IA-32（x86-32）AT&T 汇编语言手册

> [!abstract] 学习范围
> 面向初学者、计算机系统基础课程及程序机器级表示的复习者。以 Linux i386 System V ABI、GCC、GNU Assembler（GAS）和 GDB 为主。先认识具体指令、寄存器和内存，再学习 C 语言的机器级实现、机器码编码、目标文件和调试。
>
> 本文的教学组织参考课程《第三章 程序的转换与机器级表示》：第 6 页明确采用 AT&T 格式，第 17—18 页明确 IA-32 为主体并使用 Linux/GCC。正文在其基础上补充工具链、指令细节、现代编译器差异及练习。不是课件逐字转录；若课件中的简化说法和实际指令规则不同，以处理器手册及 ABI 为准。

## 章节索引

- [[#0. 认识汇编与学习环境]]
- [[#1. 数据表示与寄存器]]
- [[#2. AT&T 基本语法]]
- [[#3. 寻址方式与有效地址]]
- [[#4. 数据传送、扩展与栈]]
- [[#5. 整数算术与条件码]]
- [[#6. 位运算与移位]]
- [[#7. 比较、条件跳转与控制流]]
- [[#8. 函数调用、栈帧与 i386 System V ABI]]
- [[#9. C 数据类型在机器级的实现]]
- [[#10. 浮点、向量及字符串指令]]
- [[#11. 从 C 到机器代码：完整工具链]]
- [[#12. GDB 与机器级调试]]
- [[#13. 进阶专题：处理器执行层与特殊指令]]
- [[#14. 完整练习与答案]]
- [[#15. 查阅资料与范围说明]]

---

## 0. 认识汇编与学习环境

### 0.1 汇编语言到底是什么？

C 语言里的 `x = a + b` 只告诉编译器要完成什么任务。处理器实际执行的机器指令可能先将 `a` 读入寄存器，再加上 `b`，最后将结果写入 `x`。汇编是这些机器指令的可读符号形式。

```asm
movl $10, %eax    # 把整数 10 写入 EAX
movl $20, %edx    # 把整数 20 写入 EDX
addl %edx, %eax   # EAX = EAX + EDX，结果为 30
```

寄存器是处理器内部可被指令直接访问的小块存储。`%eax` 是寄存器名称；`$10` 表示立即数 10。这里没有定义名为 `eax` 的 C 变量，也没有访问地址 10。

### 0.2 架构、语法、汇编器、ABI 的区别

| 名称 | 意义 | 本手册选择 |
|---|---|---|
| ISA | CPU 支持的指令及其语义 | IA-32（32 位 x86） |
| 汇编语法 | 机器指令的文字写法 | AT&T |
| 汇编器 | 将汇编源文件转换成目标文件 | GNU `as` |
| 编译器 | 将高级语言翻译成低级表示 | GCC |
| ABI | 函数参数、寄存器保存、栈布局和二进制接口规则 | Linux i386 System V |
| 目标文件格式 | 二进制文件中节、符号、重定位的组织方式 | ELF32 |

IA-32 与 Intel 语法不是一回事。AT&T 和 Intel 可以描述同一条 x86 指令，区别在于文字格式；Linux 与 Windows 也可使用相同 CPU，却采用不同 ABI。

### 0.3 在 Ubuntu 中建立环境

下面以 x86-64 主机或 x86-64 虚拟机运行 32 位 Linux 程序为例。先检查架构，而不是只看 Ubuntu 版本。

```bash
uname -m                         # x86_64 表示当前是 x86-64 内核
sudo apt update                  # 更新软件包索引
sudo apt install build-essential binutils gdb  # 安装基础开发工具
sudo apt install gcc-multilib libc6-dev-i386   # 在支持的 amd64 Ubuntu 上安装 32 位开发库
```

纯汇编程序如果不依赖 C 库，只需 `as` 和 `ld` 即可生成 ELF32。某些容器、内核、ARM 主机没有 IA-32 执行支持，即使能够生成文件也不一定能够运行。Apple Silicon 的 ARM 虚拟机不能把 `-m32` 当作切换 x86 架构的开关；需要适当的 x86 工具链与模拟环境。

### 0.4 第一个完整程序：返回退出状态

保存为 `exit32.s`。这个程序只退出，不调用 C 库，适合验证 32 位汇编环境。

```asm
.section .text
.globl _start
_start:
    movl $1, %eax       # Linux i386 的 exit 系统调用号
    movl $42, %ebx      # 退出状态
    int $0x80           # 进入内核请求退出
.section .note.GNU-stack,"",@progbits
```

```bash
as --32 -g exit32.s -o exit32.o       # 生成 ELF32 可重定位目标文件
ld -m elf_i386 exit32.o -o exit32     # 链接为 32 位可执行文件
file exit32                          # 检查 ELF 类别和架构
./exit32                             # 运行
printf '%s\n' "$?"                   # 应显示 42（立即读取退出状态）
```

`_start` 是链接入口，不是 C 的 `main` 函数。这里使用 Linux i386 系统调用约定，不是普通 C 函数调用约定。`int $0x80` 不是所有系统都能使用的通用退出指令。

## 1. 数据表示与寄存器

### 1.1 位、字节、字和双字

x86 习惯把 16 位称为 word（字），32 位称为 doubleword（双字），64 位称为 quadword（四字）。这不是说 C 的 `int` 在所有平台都是双字；本文限定在常见的 i386 ABI。

| 位数 | 字节数 | AT&T 后缀 | 无符号范围 | 有符号补码范围 |
|---:|---:|---|---|---|
| 8 | 1 | `b` | 0～255 | -128～127 |
| 16 | 2 | `w` | 0～65535 | -32768～32767 |
| 32 | 4 | `l` | 0～4294967295 | -2147483648～2147483647 |
| 64 | 8 | `q` | 0～2^64-1 | -2^63～2^63-1 |

在 IA-32 中没有 64 位通用整数寄存器，64 位整数通常用一对 32 位寄存器或内存实现。表中的 `q` 主要用于后续 x86-64 整数指令；不是所有 IA-32 指令都存在 `q` 形式。

### 1.2 十六进制与补码

例如 8 位 `0xFA` 对应二进制 `11111010`。无符号解释是 250；若解释为有符号补码，则为 $250-256=-6$。相同位模式可以有不同数值含义，CPU 寄存器一般不附带 C 类型标签。

对 n 位补码，负数 $-a$ 的位模式可由 $2^n-a$ 得到。加减法结果保留低 n 位。是否超出有符号或无符号范围，应根据相应条件标志判断，而不能只看最高位。

### 1.3 IA-32 通用寄存器

| 32 位 | 16 位低半部分 | 8 位高/低部分 | 常见角色（并非固定用途） |
|---|---|---|---|
| EAX | AX | AH / AL | 累加、返回值、某些乘除指令隐含操作数 |
| EBX | BX | BH / BL | 通用数据、基址、部分位置无关代码保存 GOT 基址 |
| ECX | CX | CH / CL | 计数、可变移位量 |
| EDX | DX | DH / DL | 乘除高半部分、临时数据 |
| ESI | SI | 无 | 源索引、普通通用寄存器 |
| EDI | DI | 无 | 目的索引、普通通用寄存器 |
| EBP | BP | 无 | 常见帧指针，也可以被优化器作通用寄存器 |
| ESP | SP | 无 | 栈顶指针 |

EIP 保存指令位置，由控制转移指令改变；EFLAGS 保存条件码、控制标志等。不能用普通 `movl` 将 EIP 当成普通寄存器读写。

### 1.4 局部寄存器的覆盖规律

```text
EAX（32 位）: [31 ................ 16][15 .... 8][7 .... 0]
                                     └──── AX（16 位）────┘
                                         AH         AL
```

```asm
movl $0x12345678, %eax   # EAX = 12345678h
movb $0xAA, %al         # EAX = 123456AAh
movb $0xBB, %ah         # EAX = 1234BBAAh
movw $0xCCDD, %ax       # EAX = 1234CCDDh
```

写 AL 不会清零 AH，写 AX 也不会清零 EAX 的高 16 位。后面学习 64 位模式时，写 EAX 的特殊清零规则不要套回这里。

### 1.5 小端存储

假设把 `0x12345678` 作为四字节整数写到地址 `0x1000`，从低地址向高地址依次为：

| 地址 | 字节 |
|---|---|
| 0x1000 | 78 |
| 0x1001 | 56 |
| 0x1002 | 34 |
| 0x1003 | 12 |

小端指最低有效字节放在最低地址，而不是整个二进制串逐位反转。寄存器显示 `0x12345678` 与内存字节显示 `78 56 34 12` 没有矛盾。

### 1.6 常见 C 类型在 Linux i386 上的大小

| C 类型 | 常见大小（字节） | 说明 |
|---|---:|---|
| `char` / `unsigned char` | 1 | 普通 char 的有符号性由实现/选项决定 |
| `short` | 2 | 常见 16 位 |
| `int` / `long` | 4 | i386 ILP32 |
| `long long` | 8 | 可能通过两个 32 位寄存器运算 |
| `float` | 4 | IEEE 754 单精度 |
| `double` | 8 | IEEE 754 双精度 |
| 指针 | 4 | 32 位虚拟地址值 |

结构体大小还有填充，`sizeof` 不是把所有成员的大小机械相加。`long double` 大小和对齐依 ABI/编译选项而定。

## 2. AT&T 基本语法

### 2.1 如何阅读一条指令

```asm
movl $5, %eax      # EAX = 5
addl $3, %eax      # EAX = EAX + 3
subl $2, %eax      # EAX = EAX - 2
```

一般的双操作数指令按 `指令 源, 目的` 阅读。例如 `subl %ecx, %eax` 表示 EAX 减 ECX，而不是 ECX 减 EAX。三操作数指令应按具体指令定义理解；不能声称所有指令的操作数都按一个规则排列。

| 表达式 | 类型 | 意义 |
|---|---|---|
| `$8` | 立即数 | 常数 8 |
| `%eax` | 寄存器 | EAX 中的值 |
| `8` | 内存操作数（在数据传送语境） | 地址 8 所在内存，不是立即数 |
| `(%eax)` | 内存操作数 | EAX 指向的内存 |
| `8(%eax)` | 内存操作数 | EAX + 8 指向的内存 |
| `label` | 符号操作数 | 随指令语境可能是内存或分支目标 |
| `$label` | 立即符号地址 | 经链接解析的地址常数（位置无关代码有额外约束） |

### 2.2 指令长度后缀与内存大小

`movb` 传送 1 字节，`movw` 传送 2 字节，`movl` 传送 4 字节。有寄存器时 GAS 常能推断大小，但内存加立即数容易产生歧义。学习时建议显式写后缀。

```asm
movb $1, (%eax)       # 写 1 字节
movl $1, (%eax)       # 写 4 字节，会覆盖地址 eax 到 eax+3
movw (%eax), %dx      # 只读 2 字节
```

> [!warning] 安全前提
> 所有内存例子均假定指针已指向合法、足够大的已映射区域。这些片段不是独立程序，不能把任意整数地址直接拿来写内存。

### 2.3 GAS 中的标签、注释和伪指令

```asm
.section .rodata          # 只读数据节
message:
    .asciz "hello"        # 字符串末尾自动加入 0 字节
.section .data            # 已初始化可写数据
counter:
    .long 3               # 分配 4 字节并初始化
.section .bss             # 未初始化/零初始化数据
    .balign 4
buffer:
    .skip 16              # 保留 16 字节
.section .text
```

标签表示当前汇编位置，由汇编器与链接器决定其最终地址。`.long` 是汇编器指示，不是 CPU 指令；同理 `.globl` 不执行任何机器操作。

GNU AT&T 源文件用 `#` 写注释。课程 PPT 中使用 `//` 解释汇编指令属于教学标注，不宜不加验证地照抄到 GAS `.s` 文件。

## 3. 寻址方式与有效地址

### 3.1 从 C 数组认识地址

假设 `int a[4] = {10,20,30,40}`，起始地址存于 EAX，每个元素 4 字节。`a[2]` 的地址为 EAX + 8，取值为 30。

```asm
movl 8(%eax), %edx       # 读取 a[2]，EDX = 30
```

若 ECX 存下标 i，则可写：

```asm
movl (%eax,%ecx,4), %edx # EDX = a[i]
```

比例因子 4 来源于 `sizeof(int)`，不是因为 CPU 是 32 位就固定乘 4。

### 3.2 通用格式

AT&T 内存操作数的一般形式为：`disp(base,index,scale)`。

$$
EA=disp+R[base]+R[index]\times scale
$$

EA 是有效地址，`disp` 是位移，`base` 是基址寄存器，`index` 是变址寄存器，`scale` 取 1、2、4 或 8。比例因子省略时默认为 1。32 位地址编码中 ESP 不能作为普通 SIB 变址寄存器。

| AT&T 写法 | 有效地址 | 典型用途 |
|---|---|---|
| `(%ebx)` | EBX | 指针解引用 |
| `-4(%ebp)` | EBP-4 | 栈内局部变量 |
| `8(%ebp)` | EBP+8 | 典型有帧指针函数的第一个栈参数 |
| `(%esi,%ecx,2)` | ESI+2×ECX | short 数组 |
| `12(%ebx,%edi,4)` | EBX+4×EDI+12 | 记录中的数组字段 |
| `array(,%ecx,4)` | array+4×ECX | 32 位非 PIC 的全局数组示意 |

现代 Linux 用户程序一般采用平坦地址空间，但分段基址、分页和保护仍由系统机制处理；有效地址不等同于实际物理地址。

### 3.3 LEA 与 MOV 的关键区别

设 EAX=1000、ECX=3，且地址 1012 处的四字节值为 99。

```asm
leal (%eax,%ecx,4), %edx  # EDX = 1012，计算地址，不读内存
movl (%eax,%ecx,4), %edx  # EDX = 99，真正读取内存
```

`lea` 也经常用于普通整数计算。比如 `leal (%eax,%eax,4), %edx` 计算 EAX 的五倍，并不要求 EAX 是合法指针，因为并未解引用。LEA 不修改算术条件标志。

### 3.4 二维数组与结构体地址

C 的 `int a[3][5]` 按行优先连续存放。`a[i][j]` 的字节偏移是 $4(5i+j)$。若 EAX 为基址，ECX 为 i，EDX 为 j：

```asm
leal (%ecx,%ecx,4), %ecx   # ECX = 5i
addl %edx, %ecx             # ECX = 5i+j
movl (%eax,%ecx,4), %eax    # EAX = a[i][j]
```

二维数组不能直接套用 `4*i+4*j`。指针数组 `int *p[3]` 又是不同的数据结构，需要先读出行指针，再索引该行。

### 3.5 机器码中的寻址字段（深入理解）

IA-32 指令可含前缀、操作码、ModR/M、SIB、位移及立即数。字段不是每条指令都具备，x86 指令长度可变，最长 15 字节。以 `8b 45 08` 为例：

- `8b`：从 r/m32 到 r32 的 MOV 操作码（默认 32 位操作数模式）。
- `45` = `01 000 101`：Mod=01（8 位有符号位移），Reg=000（EAX），R/M=101（EBP）。
- `08`：位移 +8。

因此是 `movl 8(%ebp), %eax`。SIB 进一步描述比例、变址和基址。注意 ModR/M 的 Reg 字段有时是操作码扩展，不一定表示一个显式寄存器。

## 4. 数据传送、扩展与栈

### 4.1 MOV、XCHG、LEA

普通整数 `mov` 允许寄存器与寄存器、立即数与寄存器/内存、寄存器与内存之间的传送。通常不允许两个显式内存操作数。

```asm
movl (%esi), %eax       # 从源内存读取
movl %eax, (%edi)       # 写入目标内存
xchgl %eax, %edx        # 交换两个寄存器的值
```

不能把普通 `movl (%esi), (%edi)` 当成合法指令。串操作指令可以隐式访问两个地址，这是另一类指令。

### 4.2 符号扩展与零扩展

假设 AL=0xF0。将其解释为有符号 8 位是 -16，无符号则是 240。

```asm
movsbl %al, %edx        # EDX = FFFFFFF0h（-16）
movzbl %al, %ecx        # ECX = 000000F0h（240）
```

`movsbl` 中 `s` 表示符号扩展，`b` 是源大小，`l` 是目标大小。`movzbl` 对应零扩展；16→32 位可用 `movswl` / `movzwl`。

`cbtw` 将 AL 的符号扩展到 AX，`cwtl` 将 AX 的符号扩展到 EAX，`cltd` 将 EAX 的符号扩展到 EDX:EAX，为有符号除法准备被除数。它们都不是一般的两个操作数 MOV。

### 4.3 栈的基本行为

栈通常从高地址向低地址增长。假设 ESP=0x1000，EAX=0x11223344。

```asm
pushl %eax         # ESP 减 4；在新 ESP 处写入 EAX
popl %edx          # EDX 读取栈顶四字节；ESP 加 4
```

```text
执行 pushl 后：
地址 0x1000          旧栈顶上方（不属于刚压入的元素）
     0x0FFF    11
     0x0FFE    22
     0x0FFD    33
ESP→ 0x0FFC    44
```

`push`/`pop` 的大小由模式和操作数决定。本例是 32 位模式的 `pushl`/`popl`。`pushw` 只改变 2 字节；一般 C ABI 不应随意使用它破坏栈对齐。

## 5. 整数算术与条件码

### 5.1 加减、取负、增减

```asm
movl $12, %eax
addl $5, %eax     # 17
subl $3, %eax     # 14
incl %eax         # 15
negl %eax         # -15
```

`add`/`sub` 同时适用于有符号和无符号位模式。`inc`/`dec` 不修改 CF，但会影响 OF、SF、ZF、AF、PF；`neg` 计算 0 减去操作数，操作数非零时 CF=1。

### 5.2 常用条件标志

| 标志 | 英文 | 判断内容 |
|---|---|---|
| CF | Carry Flag | 无符号加法进位、减法借位 |
| OF | Overflow Flag | 有符号结果是否超出位宽 |
| ZF | Zero Flag | 结果是否为 0 |
| SF | Sign Flag | 结果最高位 |
| PF | Parity Flag | 低 8 位中 1 的数量是否为偶数 |
| AF | Auxiliary Carry | 低半字节进位/借位，BCD 等场景 |
| DF | Direction Flag | 串操作的递增/递减方向 |

CF 和 OF 可以同时为 1、同时为 0 或不同。不能用 CF 判断有符号加法是否溢出。

### 5.3 用 8 位数字理解 CF 与 OF

| 运算 | 低 8 位结果 | CF | OF | ZF | SF |
|---|---|---:|---:|---:|---:|
| 0xFF+0x01 | 0x00 | 1 | 0 | 1 | 0 |
| 0x7F+0x01 | 0x80 | 0 | 1 | 0 | 1 |
| 0x80+0x80 | 0x00 | 1 | 1 | 1 | 0 |
| 0x05-0x07 | 0xFE | 1 | 0 | 0 | 1 |
| 0x80-0x01 | 0x7F | 0 | 1 | 0 | 0 |

例如 `0x7F+1` 按无符号是 127+1=128，可以表示；按有符号是 127+1，已经超出 8 位补码的上限，所以 OF=1。

### 5.4 多字运算：ADD 与 ADC

两个 64 位无符号数分别放在 EDX:EAX 和 EDI:ESI 中（高 32 位:低 32 位）。IA-32 可利用进位完成相加。

```asm
addl %esi, %eax    # 低 32 位相加，CF 记录进位
adcl %edi, %edx    # 高 32 位相加，并加上 CF
```

若第一个数为 `0x00000001FFFFFFFF`、第二个数为 `0x0000000200000001`，低半部分结果 0，高半部分 $1+2+1=4$，最终为 `0x0000000400000000`。对应减法使用 `subl` 和 `sbbl`。两条指令之间不要插入会修改 CF 的运算。

### 5.5 乘法：MUL 与 IMUL

单操作数 `mul` 为无符号全宽乘积；单操作数 `imul` 为有符号全宽乘积。

| 指令 | 隐含被乘数 | 结果 |
|---|---|---|
| `mulb %bl` | AL | AX |
| `mulw %bx` | AX | DX:AX |
| `mull %ebx` | EAX | EDX:EAX |
| `imull %ebx` | EAX（有符号） | EDX:EAX |

`imul` 还有双、三操作数形式，只保留目标宽度的低位；`mul` 没有这些形式。

```asm
movl $7, %eax
movl $6, %ecx
imull %ecx, %eax        # EAX = 42
imull $10, %eax, %edx   # EDX = 420
```

一操作数乘法的 CF/OF 用于说明高位是否可按该指令的数值规则舍去；双/三操作数 IMUL 的 CF/OF 指示有符号乘积是否超出目标宽度。其他算术标志通常未定义，不可依赖 ZF 判断乘积为零。

### 5.6 除法：DIV 与 IDIV

除法只显式写除数，被除数位于隐含寄存器对中。32 位有符号除法前常用 `cltd` 扩展 EAX 的符号，32 位无符号除法且被除数仅为 32 位时将 EDX 清零。

```asm
movl $-17, %eax
cltd                 # EDX:EAX 表示 64 位的 -17
movl $5, %ecx
idivl %ecx           # EAX = -3，EDX = -2
```

```asm
movl $17, %eax
xorl %edx, %edx       # 高 32 位清零
movl $5, %ecx
divl %ecx            # EAX = 3，EDX = 2
```

| 操作数宽度 | 被除数 | 商 | 余数 |
|---|---|---|---|
| 8 位 | AX | AL | AH |
| 16 位 | DX:AX | AX | DX |
| 32 位 | EDX:EAX | EAX | EDX |

IDIV 的商向零截断，余数与被除数同号或为零。除数为零或商放不进指定宽度，会触发除法异常；它不通过 CF/OF 正常报告。比如最小有符号 32 位整数除以 -1 无法用 int 表示。

> [!warning] 易错点
> `cltd`（Intel 名称 CDQ）适用于有符号扩展。无符号除法不能习惯性使用 CDQ；当 EAX 最高位为 1 时，这会构造完全不同的被除数。

## 6. 位运算与移位

### 6.1 AND、OR、XOR、NOT

用 8 位位模式 `10101100`（0xAC）理解掩码：

| 操作 | 例子 | 结果 |
|---|---|---|
| 与 | 0xAC & 0x0F | 0x0C，保留低 4 位 |
| 或 | 0xAC \| 0x01 | 0xAD，设置最低位 |
| 异或 | 0xAC ^ 0x80 | 0x2C，翻转最高位 |
| 非 | ~0xAC（8 位） | 0x53，逐位取反 |

```asm
andl $0xff, %eax       # 仅保留低 8 位
orl $4, %eax           # 设置第 2 位（最低位编号 0）
xorl $4, %eax          # 翻转第 2 位
notl %eax              # 所有 32 位取反
```

AND、OR、XOR、TEST 清零 CF 和 OF，并按结果更新 SF、ZF、PF，AF 未定义。NOT 不改算术标志。`xorl %eax,%eax` 常用来清零 EAX，但也会改标志；`movl $0,%eax` 不改标志。

### 6.2 TEST 与 CMP

TEST 做按位与但不保存结果，CMP 做减法但不保存结果。两个指令主要用途是设置标志。

```asm
testl %eax, %eax        # 判断 EAX 是否为 0，并提供符号信息
jz .Lzero               # 若结果为 0 则转移
cmpl $10, %eax          # 按 EAX-10 设置标志
jg .Lgreater            # 若按有符号数 EAX > 10 则转移
```

`cmp` 的顺序是目的减源。读 `cmpl %edx,%eax` 时先写出 EAX-EDX，再决定使用有符号或无符号跳转。

### 6.3 逻辑移位与算术移位

8 位 `0xF0` 按有符号解释为 -16。右移 1 位：

- SHR：高位补 0，得到 `01111000`=0x78（120）。
- SAR：高位补原符号位，得到 `11111000`=0xF8（-8）。

```asm
shll $2, %eax      # 左移 2 位，低位补零
shrl $1, %edx      # 逻辑右移
sarl $1, %ecx      # 算术右移
```

SAL 与 SHL 同义。可变移位量使用 CL，例如 `shll %cl,%eax`，不能直接写任意 ECX/EDX 寄存器。对普通 32 位移位，硬件将计数掩成低 5 位；C 语言中移位量达到位宽则可能是未定义行为，不能用硬件行为来定义 C 语义。

移位量为零时不改变标志；非零时 CF、OF 的规则与操作种类和计数有关。OF 只有计数为 1 时具有规定的常规含义，不应把多位左移后的符号变化当作可靠 OF 规则。

### 6.4 为什么 SAR 不总等于 C 的除以 2？

C 的有符号除法向零截断，`-3/2=-1`；SAR 对负奇数相当于向负无穷取整，`-3` 算术右移一位得到 -2。编译器可能先为负数加一个偏置，再做算术右移。

```asm
movl %eax, %edx
shrl $31, %edx       # 提取符号位：负数为 1，非负数为 0
addl %edx, %eax      # 负数加 1，非负数不变
sarl $1, %eax        # 得到原有符号整数除以 2 的向零结果
```

### 6.5 循环移位、位测试与字节交换

ROL/ROR 将移出的位从另一端移回；RCL/RCR 将 CF 纳入循环。BT 把指定的位复制到 CF，BTS/BTR/BTC 还分别置位、清位、翻转。BSWAP 可交换 32 位寄存器内部的字节顺序；例如 `0x12345678` 变为 `0x78563412`。

BSF/BSR 查找最低/最高置位位置，输入为零时目标结果不可依赖，应该检查 ZF。POPCNT、LZCNT、TZCNT 需要对应的 CPU 功能支持，且与 BSF/BSR 的零输入语义不同。现代工具链不应假设任意旧 IA-32 CPU 支持它们。

## 7. 比较、条件跳转与控制流

### 7.1 有符号与无符号跳转表

设刚执行 `cmpl B,A`（这里 A、B 代指合法操作数），等价于计算 A-B 的标志。

| 关系 | 有符号 | 无符号 | 标志条件（有符号 / 无符号） |
|---|---|---|---|
| 等于 | JE/JZ | JE/JZ | ZF=1 |
| 不等于 | JNE/JNZ | JNE/JNZ | ZF=0 |
| 大于 | JG | JA | ZF=0 且 SF=OF / CF=0 且 ZF=0 |
| 大于等于 | JGE | JAE | SF=OF / CF=0 |
| 小于 | JL | JB | SF≠OF / CF=1 |
| 小于等于 | JLE | JBE | ZF=1 或 SF≠OF / CF=1 或 ZF=1 |

| 单标志跳转 | 条件 |
|---|---|
| JC / JNC | CF=1 / CF=0 |
| JO / JNO | OF=1 / OF=0 |
| JS / JNS | SF=1 / SF=0 |
| JP / JNP | PF=1 / PF=0 |

`jb` 与 `jc` 是同义条件，`jae` 与 `jnc` 也是。看到不同助记符并不一定代表不同机器指令。

### 7.2 具体比较：-1 和 1

EAX=0xFFFFFFFF，EDX=1。执行 `cmpl %edx,%eax` 后，低 32 位结果为 0xFFFFFFFE，CF=0、ZF=0、SF=1、OF=0。

- 按有符号：-1 小于 1，所以 JL 成立。
- 按无符号：4294967295 大于 1，所以 JA 成立。

这正是同一条 CMP 后需要不同 Jcc 的原因。

### 7.3 if/else：将分支写成标签

假定 EAX 和 EDX 分别为有符号 int a 和 b，选择较大值写回 EAX。

```asm
cmpl %edx, %eax        # 比较 a 与 b
jge .Ldone             # a>=b 则已经得到正确结果
movl %edx, %eax        # 否则选 b
.Ldone:
```

优化器可能用 `cmovl %edx,%eax` 代替分支（需要支持 CMOV 的处理器）；条件传送读取源内存的行为不等同于 C 短路求值，不能借它避开非法内存访问。

### 7.4 SETcc 与布尔结果

`setcc` 写 1 字节（0 或 1）。例如：

```asm
cmpl %edx, %eax
setl %al                # 有符号比较 a < b
movzbl %al, %eax        # 把布尔值扩展成 32 位 int
```

若只执行 `setl %al`，EAX 的高 24 位仍是旧值。因此 C 函数返回 int 时，常需先清零或使用 MOVZX 扩展。

### 7.5 while、do-while 与 for

考虑 `int sum(int n)`，当 n>0 时累加 1 到 n。这里假定结果在 int 范围内，避免 C 有符号溢出的未定义行为。

```asm
# 输入 ECX=n，输出 EAX=sum
xorl %eax, %eax
.Ltest:
    testl %ecx, %ecx
    jle .Lend
    addl %ecx, %eax
    decl %ecx
    jmp .Ltest
.Lend:
```

while 先检查条件，循环可能零次执行；do-while 的条件通常在循环体之后，至少执行一次。for 可转成初始化、条件、循环体、更新四个部分。编译器也可能将循环旋转，出现一次外层判断和底部回跳。

### 7.6 switch、跳转表与短路表达式

switch 分支密集时可用跳转表：先减最小 case 值，将索引归一化，再做无符号上界检查，最后间接跳转。稀疏 case 可能用比较链或二叉比较树。AT&T 间接跳转写成 `jmp *%eax` 或 `jmp *(%edx,%ecx,4)`；普通 `jmp .Ltarget` 是直接跳转。

`a && b` 先判断 a，只有非零才需要计算 b；`a || b` 先判断 a，只有零才需要计算 b。若 b 有函数调用、内存访问等副作用，这种求值次序不能随意交换。

## 8. 函数调用、栈帧与 i386 System V ABI

### 8.1 CALL 和 RET 做了什么

近 `call` 将下一条指令的返回地址压栈，并跳到目标函数；近 `ret` 从栈顶弹出返回地址并跳回。CALL 本身并不自动保存所有通用寄存器，也不自动创建 EBP 栈帧。

在 C 调用中，参数位置、返回值和寄存器的保存由 ABI 规定。

### 8.2 常见 i386 C 调用规则

| 项目 | 本文采用的普通 Linux i386 C ABI |
|---|---|
| 参数 | 通常通过栈传递；第一参数最靠近返回地址 |
| 整数返回 | EAX；普通 64 位整数返回 EDX:EAX |
| 浮点返回 | 常见传统 ABI 通过 x87 ST(0) |
| 调用者保存（可能被改写） | EAX、ECX、EDX |
| 被调用者保存（须恢复） | EBX、ESI、EDI、EBP、ESP |
| 参数清理 | 普通 C 调用由调用者负责 |
| 栈对齐 | 现代 Linux i386 GCC 环境通常在 call 前 16 字节对齐；旧环境规则可能不同 |

结构体返回、特殊调用属性、向量参数和跨语言接口有额外规则。不要把所有 i386 函数都假定为固定栈帧，也不要把 Windows stdcall/fastcall 与本文规则混用。

### 8.3 典型栈帧与参数位置

```asm
pushl %ebp         # 保存调用者的帧指针
movl %esp, %ebp    # 建立本函数帧指针
subl $16, %esp     # 为局部变量预留空间
```

在上述典型序言后：

```text
高地址
EBP+12    第二个 4 字节参数
EBP+8     第一个 4 字节参数
EBP+4     返回地址
EBP       保存的旧 EBP
EBP-4     局部变量 / 临时值（示例）
 ...      其他局部空间、填充
ESP       当前栈顶
低地址
```

函数结尾的 `leave` 等价于恢复 ESP 到 EBP 再弹出旧 EBP；随后 `ret` 返回。若编译器省略帧指针，就必须按实际 ESP 相对偏移读代码。

### 8.4 完整算例：C 调用手写 add32

保存为 `add32.s`：

```asm
.section .text
.globl add32
.type add32, @function
add32:
    pushl %ebp             # 保存帧指针
    movl %esp, %ebp        # 建立栈帧
    movl 8(%ebp), %eax     # 读取 a
    addl 12(%ebp), %eax    # 加上 b
    leave                  # 恢复栈帧
    ret                    # 结果在 EAX
.size add32, .-add32
.section .note.GNU-stack,"",@progbits
```

保存为 `main.c`：

```c
#include <stdio.h>

int add32(int a, int b); // 声明外部汇编函数

int main(void)
{
    printf("%d\n", add32(12, 30)); // 输出 42
    return 0;
}
```

```bash
gcc -m32 -g -O0 main.c add32.s -o demo32  # C 与汇编共同链接
./demo32                                 # 42
objdump -d demo32                        # 查看实际机器指令
```

此例需要 32 位 C 开发库；前面的纯汇编例子不需要。`.globl` 导出函数符号，`.type`、`.size` 提供 ELF 符号信息。若从 C++ 调用，应通过 `extern "C"` 声明对应的 C 链接名称。

### 8.5 无帧指针的叶子函数

叶子函数不调用其他函数，可以直接按入口 ESP 的偏移读取参数：

```asm
# 函数入口：(%esp) 是返回地址
# 不改变 ESP，因此 4(%esp) 和 8(%esp) 始终是前两个 int 参数
movl 4(%esp), %eax
addl 8(%esp), %eax
ret
```

如果之后插入了 `pushl`，这些偏移就会变化。考试中看到 `(%esp)` 时先检查此前执行过多少 push、pop、sub、add；不能固定认为 `4(%esp)` 永远是第一参数。

### 8.6 寄存器保存与递归

调用者保存寄存器的意思是：调用者若还需要原值，必须在 call 前自行保存。被调用者保存寄存器的意思是：函数若改写它，则必须在返回前恢复其进入函数时的值。

递归函数每次进入都具有独立的返回地址、参数和必要的局部状态。编译器可能进行尾调用优化，令一次调用改成跳转。观察递归栈时可从简单递归函数开始，不需要手工假定每层的栈帧大小相同。

## 9. C 数据类型在机器级的实现

### 9.1 指针、数组与指针数组

```c
int read_item(const int *a, int i)
{
    return a[i]; // 假设下标合法
}
```

在无帧指针的 i386 叶子函数中可实现为：

```asm
movl 4(%esp), %eax        # 数组首元素指针
movl 8(%esp), %edx        # 下标 i
movl (%eax,%edx,4), %eax  # 读取元素
ret
```

`a+i` 是地址，`a[i]` 是该地址处的值。C 的 `sizeof(a)` 对真实数组和函数形参中的数组写法有区别：形参通常调整为指针类型。

### 9.2 结构体的偏移与对齐

```c
struct Item
{
    char tag;
    int count;
    short code;
};
```

常见 i386 GCC 默认布局：tag 偏移 0，count 偏移 4，code 偏移 8，结构体总长 12（末尾可能有填充）。实际布局应使用 `sizeof` 和 `offsetof` 验证。

```c
#include <stdio.h>
#include <stddef.h>

struct Item
{
    char tag;
    int count;
    short code;
};

int main(void)
{
    printf("size=%zu, count=%zu, code=%zu\n", sizeof(struct Item),
           offsetof(struct Item, count), offsetof(struct Item, code));
    return 0;
}
```

假设 EAX 指向 `Item`，`movl 4(%eax),%edx` 读 count；`movswl 8(%eax),%edx` 读有符号 short code 并扩展到 32 位。若 C 声明是 `unsigned short`，使用 `movzwl`。

### 9.3 union 与内存重叠

union 的不同成员共享存储，成员偏移通常均为 0；union 大小至少足以存下最大成员，并满足整体对齐。结构体成员一般占据不同偏移。跨成员读取涉及 C 语言规则，不能只靠内存布局判断其可移植性。

### 9.4 指针链与函数指针

假设 EAX 存在结构体地址，偏移 4 处是一个指向下一结点的指针。`movl 4(%eax),%eax` 得到 next 的地址，不是 next 所指结构体的全部内容。间接调用常见 `call *%eax`，表示目标地址在 EAX 内；`call *(%eax)` 表示先从内存读取函数地址。

### 9.5 安全边界与防御性调试

C 数组越界不一定立刻产生段错误。若访问的内存恰好已经映射，就可能读写相邻变量。应从源码层面验证索引、长度与对象生存期，使用调试工具发现问题。现代编译器可能提供栈保护、位置无关执行、不可执行栈等机制，它们是防御层，不是允许越界的理由。

```bash
gcc -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer check.c -o check
./check
```

示例采用主机默认位宽，32 位 sanitizer 运行库需额外支持。不要在生产程序中为了让旧课件的地址一致而关闭保护机制。

## 10. 浮点、向量及字符串指令

### 10.1 x87 浮点寄存器栈

x87 有 8 个逻辑栈位置 ST(0) 到 ST(7)，与通用整数栈 ESP 不同。`flds`/`fldl` 从内存载入单/双精度到 x87 栈顶，`fstps`/`fstpl` 将值保存到内存并弹出。下面的片段假定 EAX、EDX 分别指向合法 double 值，ECX 指向输出位置。

```asm
fldl (%eax)       # ST(0)=a
faddl (%edx)      # ST(0)=a+b
fstpl (%ecx)      # 输出结果并弹出 x87 栈
```

x87 内部扩展精度、舍入控制和浮点异常与 SSE 不完全相同。复杂的 `fsubp`/`fdivp` 操作数顺序在 GNU AT&T 助记符与 Intel 文档间存在历史差异，遇到应核对汇编器手册和反汇编结果。

### 10.2 SSE/SSE2 标量浮点（理解性拓展）

在支持 SSE2 的 IA-32 CPU 上可使用 XMM 寄存器；编译选项可能选择 SSE 执行标量浮点运算，但普通 i386 ABI 的参数传递与返回规则仍应遵守。

```asm
movsd (%eax), %xmm0    # 从内存读取一个 double
addsd (%edx), %xmm0    # 标量双精度相加
movsd %xmm0, (%ecx)    # 保存低 64 位结果
```

`movsd` 在 SSE 语境是标量双精度传送，另有名称相同/相近的字符串助记符，必须结合操作数与编码判断。x87 的 `fldl` 是 double，不是整数 l 后缀的 32 位。

### 10.3 串操作与 DF

`movsb/movsw/movsl` 隐式使用 ESI、EDI；DF=0 时地址递增，DF=1 时递减。`rep movsb` 重复 ECX 次，常用于连续字节复制；前提是源、目标范围合法，且重叠方向正确。普通 C ABI 要求函数边界 DF 清零。

```asm
cld               # 方向设为正向
rep movsb         # 假定 ESI=源，EDI=目标，ECX=字节数，区域不重叠
```

复制结束后 ECX 通常为 0，ESI/EDI 已移动。它不是保持原寄存器值的普通 C `memcpy` 调用，也不能对所有重叠区域直接使用。

## 11. 从 C 到机器代码：完整工具链

### 11.1 四个转换阶段

```bash
gcc -m32 -E main.c -o main.i        # 预处理
gcc -m32 -O0 -S main.i -o main.s     # 编译为汇编
gcc -m32 -c main.s -o main.o        # 汇编为可重定位目标文件
gcc -m32 main.o add32.s -o main     # 链接程序
```

实际编译器内部可以直接生成目标文件或使用集成汇编器；四阶段划分是理解工具链的模型。`.i`、`.s`、`.o` 的功能不同，`.o` 即使含机器指令也可能有尚未解析的外部符号。

### 11.2 观察编译器的输出

```bash
gcc -m32 -O0 -fno-omit-frame-pointer -masm=att -S main.c -o main_O0.s
gcc -m32 -O2 -masm=att -S main.c -o main_O2.s
diff -u main_O0.s main_O2.s         # 比较汇编文本
```

-O0 更容易辨认源码中的局部变量；-O2 可合并运算、消除冗余、内联函数、省略帧指针。不要假定每行 C 恰好对应一条汇编指令。PIE/PIC、栈保护及 GCC 版本也会改变输出。

### 11.3 ELF、符号与重定位

| 命令 | 用途 |
|---|---|
| `file main.o` | 判断位宽、架构和文件类型 |
| `readelf -h main.o` | ELF 头部 |
| `readelf -S main.o` | 节表，例如 .text、.data、.bss |
| `readelf -s main.o` | 符号表 |
| `readelf -r main.o` | 重定位记录 |
| `readelf -l main` | 可执行文件的程序头/加载段 |
| `nm -n main` | 按地址排列符号 |
| `objdump -dr main.o` | 反汇编并显示重定位 |
| `objdump -d -M att main` | AT&T 语法反汇编 |
| `objdump -d -M intel main` | 同一机器码以 Intel 风格呈现 |

ELF 的节主要供链接和分析使用，运行时加载主要由程序头描述的段决定。`.bss` 可以占用进程内存却不需要在文件中保存相同数量的零字节。链接时重定位解决符号位置；动态加载还可能经由 GOT/PLT 解析外部符号。

### 11.4 PIC、PIE 与现代代码的额外指令（深入理解）

32 位 x86 没有普通通用 RIP 相对寻址形式，位置无关代码常借助 thunk 获得当前代码地址，并结合 GOT 访问全局符号。因此编译结果可能出现 `__x86.get_pc_thunk.*` 等辅助函数。PIE 允许主程序随 ASLR 改变加载基址；不应把课件中的固定 0x0804xxxx 地址当成现代 Linux 的不变规定。

## 12. GDB 与机器级调试

### 12.1 启动与查看代码

先用 `gcc -m32 -g -O0 main.c add32.s -o demo32` 生成带调试信息的程序。

```bash
gdb ./demo32
```

```gdb
set disassembly-flavor att
break add32
run
disassemble /r add32
info registers eax ebx ecx edx esp ebp eip eflags
x/6wx $esp
x/12i $eip
```

`disassemble /r` 展示指令字节和助记符。GDB 中的 `$eax` 是调试器表达式的寄存器写法，与 AT&T 源码的 `%eax` 不同。`x/6wx` 表示读取 6 个 4 字节 word，以十六进制显示。

### 12.2 逐条执行与检查内存

| GDB 命令 | 功能 |
|---|---|
| `si` / `stepi` | 执行一条机器指令，进入函数调用 |
| `ni` / `nexti` | 指令级单步，通常越过函数调用 |
| `step` / `next` | 源码行级单步 |
| `finish` | 执行到当前函数返回 |
| `display/i $pc` | 每次停止自动显示当前位置指令 |
| `p/x $eax` | 十六进制打印 EAX |
| `p/d (int)$eax` | 按有符号 32 位整数解释 EAX |
| `x/16bx $esp` | 逐字节查看栈 |
| `x/s address` | 将指定有效地址读为以 NUL 结束的字符串 |
| `bt` | 查看调用栈 |
| `info frame` | 查看当前栈帧 |
| `info breakpoints` | 查看断点 |
| `continue` | 继续运行 |
| `quit` | 退出调试器 |

执行 `pushl %ebp` 前后分别查看 ESP 和内存，观察其减少 4；执行 `movl %esp,%ebp` 后再检查 EBP+8。这样比直接背栈图更有用。

### 12.3 条件码调试

以 `addb` 为例，先明确操作数只有 8 位，然后在该指令前停住，执行 `si`，立即查看 `info registers eflags`。如果随后执行 TEST 或 ADD，之前的条件码已经可能被覆盖。应在目标指令执行后马上观察，不要在整个函数结束后猜测中间标志。

## 13. 进阶专题：处理器执行层与特殊指令

### 13.1 指令指针、分支距离、字节编码

相对跳转的位移以跳转指令后的地址为基准，而不是该指令第一个字节的地址。以短跳转编码 `EB FE` 为例，位移 FEh 按 8 位补码是 -2，目标为下一条指令地址减 2，即回到这条跳转本身。只用于理解编码，不要把它当作可正常结束的程序。

近 CALL 常用相对位移编码；链接器可能调整位移或生成 PLT 调用。反汇编工具显示的地址并不等于文件中的偏移，需结合 ELF 节与段映射。

### 13.2 用户态与特权指令

CS/DS/SS/ES/FS/GS 是段寄存器；控制寄存器 CR0/CR3 等与地址转换、保护有关。在普通 Linux 用户进程中，许多特权操作（如修改控制寄存器、CLI/STI、某些 I/O 指令）不可直接执行。IN/OUT 访问的是端口 I/O，不是 C 的输入输出函数。了解这些指令的作用即可，不要在用户程序中尝试任意修改系统状态。

### 13.3 原子操作的概念

普通读-改-写序列可能被其他线程交错执行。x86 提供 `lock` 前缀与一些原子读改写指令。`xchg` 对内存操作数具有隐式锁定语义。`cmpxchg` 比较累加器与目标，按比较结果更新目标或累加器；多线程中的正确性还取决于语言内存模型。C/C++ 中优先使用标准原子类型，不把 `volatile` 当作线程同步。

### 13.4 系统调用与库函数

本文开头的 `int $0x80` 是 Linux i386 系统调用入口之一。普通 C 函数 `write`、`printf` 由用户态 ABI 调用；它们可能进一步进入内核，也可能只是缓冲或计算。`printf` 不是 CPU 指令，系统调用编号也不是跨架构通用常数。

## 14. 完整练习与答案

### 14.1 函数：计算三个 int 中的最大值

保存为 `max3_32.s`，可与声明 `int max3_32(int,int,int);` 的 C 程序链接。

```asm
.text
.globl max3_32
.type max3_32, @function
max3_32:
    movl 4(%esp), %eax      # 先假定 a 最大
    cmpl 8(%esp), %eax      # 比较 a 与 b
    jge .Lcheck_c
    movl 8(%esp), %eax      # 更新为 b
.Lcheck_c:
    cmpl 12(%esp), %eax     # 当前最大值与 c 比较
    jge .Lreturn
    movl 12(%esp), %eax
.Lreturn:
    ret
.size max3_32, .-max3_32
.section .note.GNU-stack,"",@progbits
```

用 `(3,9,5)`、`(-1,-8,-3)`、`(4,4,4)` 测试，应分别返回 9、-1、4。这里用有符号跳转 JGE，若形参改成 unsigned，则应改为 JAE。

### 14.2 函数：数组求和

输入是 `const int *a` 与非负元素数 `unsigned n`，输出 int（前提是所有有符号加法结果可表示）。

```asm
.text
.globl sum32
.type sum32, @function
sum32:
    movl 4(%esp), %edx      # EDX = a
    movl 8(%esp), %ecx      # ECX = n
    xorl %eax, %eax         # sum = 0
    testl %ecx, %ecx
    jz .Lsum_end
.Lsum_loop:
    addl (%edx), %eax       # 累加当前元素
    addl $4, %edx           # 指针前移一个 int
    decl %ecx
    jnz .Lsum_loop
.Lsum_end:
    ret
.size sum32, .-sum32
.section .note.GNU-stack,"",@progbits
```

该实现没有使用 EBX、ESI、EDI 等需要保留的寄存器。n 为 0 时不解引用 a。用 `{3,-1,7,2}` 和 n=4 测试应得 11；n=0 得 0。

### 14.3 读汇编还原 C：数组下标

```asm
movl 4(%esp), %eax
movl 8(%esp), %ecx
movswl (%eax,%ecx,2), %eax
ret
```

在本文 ABI 下，第一参数是基址，第二参数是下标；比例因子 2 说明元素大小为 2 字节，符号扩展表示将 16 位有符号值转换为 int。一种等价 C 表达式是 `return a[i];`，其中 `a` 为 `const short *`。但仅凭汇编不能唯一恢复源码中的变量名称或高级数据结构。

### 14.4 读汇编还原 C：符号扩展与整数除法

```asm
movl 4(%esp), %eax
cltd
idivl 8(%esp)
movl %edx, %eax
ret
```

先装入被除数，对其进行符号扩展，再用第二参数做有符号除法。EDX 为余数，最后放入返回寄存器 EAX。对应 `int remainder(int a,int b) { return a % b; }`，前提是 b 非零且除法商可表示。

### 14.5 诊断型小题

1. `movl $0x12345678,%eax; movb $0xFF,%al` 后 EAX？答案 `0x123456FF`。
2. `xorl %eax,%eax; incl %eax` 后 CF？答案 0，XOR 清 CF，INC 保留 CF。
3. `cmpl $5,%eax; jb .Lx`，EAX=-1 时是否跳？按无符号比较不跳。
4. `leal 8(%eax,%eax,4),%edx`，EAX=3，EDX？23。
5. EAX=0xFFFFFFFF，执行 `addl $1,%eax`：EAX=0，CF=1，ZF=1，OF=0，SF=0。
6. 为什么 `movl (%eax),(%edx)` 不行？普通 MOV 不允许两个显式内存操作数；需中转寄存器。

## 15. 查阅资料与范围说明

- 课程：用户提供的《第三章 程序的转换与机器级表示》，重点页 6、13、17—44（语法、GCC、寄存器、寻址、整数运算与条件转移）；本手册还独立展开调用、数据布局和调试。
- Intel SDM（架构和完整指令定义）：https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
- GNU Assembler 文档：https://sourceware.org/binutils/docs/as/
- GCC x86 选项：https://gcc.gnu.org/onlinedocs/gcc/x86-Options.html
- i386 psABI 项目：https://gitlab.com/x86-psABIs/i386-ABI
- GNU Binutils：https://sourceware.org/binutils/docs/binutils/
- GDB：https://sourceware.org/gdb/current/onlinedocs/gdb/

本文是常用用户态指令和机器级分析教程，不试图逐条重印整套 IA-32 指令手册。涉及处理器可选扩展、操作系统特权、平台调用细节时，应查询上述官方文档。下一册 10 专门介绍从 IA-32 到 x86-64 的新增部分与 System V AMD64 ABI。

> [!note] 编写与验证范围
> 本次校验：本文 36 个 `asm` 代码块均通过 GNU `as --32` 汇编；`exit32` 和包含 `add32`、`max3_32`、`sum32` 的测试程序通过 ELF32 汇编、链接。当前测试容器不支持直接执行 ELF32（Exec format error），因此未在该环境运行这些 32 位程序，也未运行需要 32 位 libc 的示例。文中的输出是按指令和 ABI 推导的预期结果。
