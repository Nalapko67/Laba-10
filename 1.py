import tkinter as tk
from tkinter import messagebox


class Telement:
    def __init__(self, left: "Telement | None" = None, right: "Telement | None" = None):
        self.left = left
        self.right = right

    def result(self) -> float:
        return 0.0


class Number(Telement):
    def __init__(self, value: float):
        super().__init__(None, None)
        self.value = float(value)

    def result(self) -> float:
        return self.value


class Plus(Telement):
    def __init__(self, left: Telement, right: Telement):
        super().__init__(left, right)

    def result(self) -> float:
        return self.left.result() + self.right.result()


class Mult(Telement):
    def __init__(self, left: Telement, right: Telement):
        super().__init__(left, right)

    def result(self) -> float:
        return self.left.result() * self.right.result()


class ExpressionParser:
    def __init__(self, text: str, variables: dict[str, float]):
        self.tokens = self._tokenize(text)
        self.pos = 0
        self.variables = variables

    def _tokenize(self, text: str) -> list[str]:
        cleaned = text.strip().replace(",", ".")
        tokens: list[str] = []
        i = 0
        n = len(cleaned)
        while i < n:
            ch = cleaned[i]
            if ch.isspace():
                i += 1
                continue
            if ch in "+*()":
                tokens.append(ch)
                i += 1
            elif ch.isdigit() or ch == ".":
                start = i
                dot_count = 0
                while i < n and (cleaned[i].isdigit() or cleaned[i] == "."):
                    if cleaned[i] == ".":
                        dot_count += 1
                    i += 1
                if dot_count > 1:
                    raise ValueError(f"Некоректне число у виразі: {cleaned[start:i]}")
                tokens.append(cleaned[start:i])
            elif ch.isalpha():
                tokens.append(ch.lower())
                i += 1
            else:
                raise ValueError(f"Недопустимий символ у виразі: '{ch}'")
        return tokens

    def _peek(self) -> str | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _consume(self) -> str:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> Telement:
        if not self.tokens:
            raise ValueError("Порожній вираз.")
        node = self._parse_plus()
        if self._peek() is not None:
            raise ValueError(f"Зайвий елемент у виразі: '{self._peek()}'")
        return node

    def _parse_plus(self) -> Telement:
        node = self._parse_mult()
        while self._peek() == "+":
            self._consume()
            right = self._parse_mult()
            node = Plus(node, right)
        return node

    def _parse_mult(self) -> Telement:
        node = self._parse_primary()
        while self._peek() == "*":
            self._consume()
            right = self._parse_primary()
            node = Mult(node, right)
        return node

    def _parse_primary(self) -> Telement:
        tok = self._peek()
        if tok is None:
            raise ValueError("Неочікуваний кінець виразу.")
        if tok == "(":
            self._consume()
            node = self._parse_plus()
            if self._peek() != ")":
                raise ValueError("Відсутня закриваюча дужка ')'.")
            self._consume()
            return node
        if tok == "+":
            self._consume()
            return self._parse_primary()
        self._consume()
        if tok in self.variables:
            return Number(self.variables[tok])
        try:
            return Number(float(tok))
        except ValueError:
            raise ValueError(f"Невідома змінна або некоректний токен: '{tok}'")


class InterpreterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Обчислення виразу")
        self.root.geometry("460x420")
        self._build_ui()

    def _build_ui(self):
        expr_box = tk.LabelFrame(self.root, text="Вирази", padx=10, pady=8)
        expr_box.pack(fill=tk.X, padx=12, pady=(10, 6))

        tk.Label(expr_box, text="x:").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.entry_x_expr = tk.Entry(expr_box)
        self.entry_x_expr.insert(0, "2+3")
        self.entry_x_expr.grid(row=0, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        tk.Label(expr_box, text="y (опційно):").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.entry_y_expr = tk.Entry(expr_box)
        self.entry_y_expr.insert(0, "0")
        self.entry_y_expr.grid(row=1, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        tk.Label(expr_box, text="f(x, y):").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.entry_fx_expr = tk.Entry(expr_box)
        self.entry_fx_expr.insert(0, "x*x+2*x+3")
        self.entry_fx_expr.grid(row=2, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        expr_box.columnconfigure(1, weight=1)

        res_box = tk.LabelFrame(self.root, text="Результати обчислення", padx=10, pady=8)
        res_box.pack(fill=tk.X, padx=12, pady=6)

        tk.Label(res_box, text="x =").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.entry_res_x = tk.Entry(res_box, state="readonly")
        self.entry_res_x.grid(row=0, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        tk.Label(res_box, text="y =").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.entry_res_y = tk.Entry(res_box, state="readonly")
        self.entry_res_y.grid(row=1, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        tk.Label(res_box, text="f(x, y) =").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.entry_res_f = tk.Entry(res_box, state="readonly")
        self.entry_res_f.grid(row=2, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        res_box.columnconfigure(1, weight=1)

        prec_box = tk.LabelFrame(self.root, text="Точність", padx=10, pady=8)
        prec_box.pack(fill=tk.X, padx=12, pady=6)

        self.var_dec = tk.StringVar(value="2")
        self.combo_dec = tk.Spinbox(
            prec_box,
            from_=0,
            to=8,
            textvariable=self.var_dec,
            width=6,
            command=self.calculate,
        )
        self.combo_dec.pack(side=tk.LEFT)
        self.var_dec.trace_add("write", lambda *_: self.calculate())
        tk.Label(prec_box, text="десяткових знаків").pack(side=tk.LEFT, padx=(8, 0))

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Обчислити", width=14, command=self.calculate).pack(side=tk.LEFT, padx=8)
        tk.Button(btn_frame, text="Вихід", width=14, command=self.root.quit).pack(side=tk.LEFT, padx=8)

        self.calculate()

    def _set_readonly(self, widget: tk.Entry, text: str):
        widget.configure(state="normal")
        widget.delete(0, tk.END)
        widget.insert(0, text)
        widget.configure(state="readonly")

    def calculate(self):
        try:
            dec_raw = self.var_dec.get().strip()
            dec = int(dec_raw)
            if dec < 0 or dec > 12:
                raise ValueError("Кількість десяткових знаків має бути від 0 до 12.")

            x_tree = ExpressionParser(self.entry_x_expr.get(), {}).parse()
            x_val = x_tree.result()

            y_raw = self.entry_y_expr.get().strip()
            y_val = ExpressionParser(y_raw, {"x": x_val}).parse().result() if y_raw else 0.0

            f_tree = ExpressionParser(self.entry_fx_expr.get(), {"x": x_val, "y": y_val}).parse()
            f_val = f_tree.result()

            fmt = f"{{:.{dec}f}}"
            self._set_readonly(self.entry_res_x, fmt.format(x_val))
            self._set_readonly(self.entry_res_y, fmt.format(y_val))
            self._set_readonly(self.entry_res_f, fmt.format(f_val))
        except ValueError as exc:
            messagebox.showerror("Помилка", str(exc))


if __name__ == "__main__":
    root = tk.Tk()
    app = InterpreterApp(root)
    root.mainloop()