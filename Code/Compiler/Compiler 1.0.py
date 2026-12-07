# compiler.py

# Token 
class Token:
    def __init__(self, type_, value):
        self.type = type_   
        self.value = value 

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)})"


class NumberNode:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Number({self.value})"


class VariableNode:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Variable({self.name!r})"


class BinaryOpNode:
    def __init__(self, operator, left, right):
        self.operator = operator
        self.left = left
        self.right = right

    def __repr__(self):
        return f"BinaryOp({self.left}, {self.operator!r}, {self.right})"


class AssignmentNode:
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Assignment({self.name!r}, {self.value})"


# lexer
def lexer(code):
    tokens = []
    words = code.split()

    for word in words:
        if word.isidentifier():
            tokens.append(Token("IDENTIFIER", word))
        elif word.isdigit():
            tokens.append(Token("NUMBER", int(word)))
        elif word in ("=", "+", "-",):
            tokens.append(Token("SYMBOL", word))
        else:
            raise ValueError(f"Unbekanntes Token: {word}")

    return tokens

# parser
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, value):
        token = self.current_token()
        if token and token.value == value:
            self.pos += 1
            return token
        else:
            raise ValueError(f"Erwartet: {value}, gefunden: {token} Unerwartetes Token")

    def parse_factor(self):
        token = self.current_token()
        if token and token.type == "NUMBER":
            self.pos += 1
            return NumberNode(token.value)

        elif token and token.type == "IDENTIFIER":
            self.pos += 1
            return VariableNode(token.value)

        raise ValueError(f"Erwartet eine Zahl oder einen Bezeichner, gefunden: {token}")

    def parse_identifier(self):
        token = self.current_token()
        if token and token.type == "IDENTIFIER":
            self.pos += 1
            return token.value
        else:
            raise ValueError(f"Erwartet einen Bezeichner, gefunden: {token}")

    def parse_expression(self):
        result = self.parse_factor()
        while self.current_token() and self.current_token().value in ("+", "-"):
            op = self.eat(self.current_token().value)
            right = self.parse_factor()
            result = BinaryOpNode(op.value, result, right)
        return result

    def parse_statement(self):
        if (self.current_token() and self.current_token().type == "IDENTIFIER" 
            and self.pos + 1 < len(self.tokens) 
            and self.tokens[self.pos + 1].value == "="):

            var_name = self.parse_identifier()
            self.eat("=")
            value = self.parse_expression()
            return AssignmentNode(var_name, value)

        return self.parse_expression()

class code_Generator:
    def __init__(self):
        self.temp_counter = 0
        self.declared_variables = set()

    def new_temp(self):
        name = f"__compiler_tmp_{self.temp_counter}"
        self.temp_counter += 1
        return name

    def generate_expression(self, node):
        
        if isinstance(node, NumberNode):
            return [f"A = {str(node.value)}",
                    "A, wD, nj"
                    ]

        if isinstance(node, VariableNode):
            return [ node.name, 
                    "A, wD, nj"
                    ]

        if isinstance(node, BinaryOpNode):
            lines = self.generate_expression(node.left)

            temp = self.new_temp()
            lines.extend([
                f"{temp}=0",
                f"{temp}=D"
            ])

            lines.extend(self.generate_expression(node.right))

            lines.append(temp)
            if node.operator == "+":
                lines.append("D+A, wD, nj")
            elif node.operator == "-":
                lines.append("A-D, wD, nj")

            return lines

    def generate_assignment(self, node):
        if isinstance(node, AssignmentNode):
            lines = []

            if node.name not in self.declared_variables:
                lines.append(f"{node.name}=0")
                self.declared_variables.add(node.name)

            lines.extend(self.generate_expression(node.value))
            lines.append(f"{node.name} = D")
            return lines

        return self.generate_expression(node)

tree = Parser(lexer("x = 5 + 2")).parse_statement()

generator = code_Generator()
assembly = generator.generate_statement(tree)

print("\n".join(assembly))