from abc import ABC, abstractmethod
from datetime import date


# ===================== TRANSACAO =====================

class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass


class Deposito(Transacao):
    def __init__(self, valor: float):
        self.valor = valor

    def registrar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)


class Saque(Transacao):
    def __init__(self, valor: float):
        self.valor = valor

    def registrar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)


# ===================== HISTORICO =====================

class Historico:
    def __init__(self):
        self.transacoes = []

    def adicionar_transacao(self, transacao: Transacao):
        self.transacoes.append(transacao)


# ===================== CONTA =====================

class Conta:
    def __init__(self, cliente, numero: int, agencia: str = "0001"):
        self._saldo = 0.0
        self.numero = numero
        self.agencia = agencia
        self.cliente = cliente
        self.historico = Historico()

    def saldo(self) -> float:
        return self._saldo

    @classmethod
    def nova_conta(cls, cliente, numero: int):
        return cls(cliente, numero)

    def sacar(self, valor: float) -> bool:
        if valor <= 0 or valor > self._saldo:
            print("Saque inválido.")
            return False
        self._saldo -= valor
        return True

    def depositar(self, valor: float) -> bool:
        if valor <= 0:
            print("Depósito inválido.")
            return False
        self._saldo += valor
        return True


class ContaCorrente(Conta):
    def __init__(self, cliente, numero: int, limite: float = 500.0, limite_saques: int = 3):
        super().__init__(cliente, numero)
        self.limite = limite
        self.limite_saques = limite_saques
        self._saques_realizados = 0

    def sacar(self, valor: float) -> bool:
        if self._saques_realizados >= self.limite_saques:
            print("Limite de saques excedido.")
            return False
        if valor > self.limite:
            print("Valor excede o limite.")
            return False
        if super().sacar(valor):
            self._saques_realizados += 1
            return True
        return False


# ===================== CLIENTE =====================

class Cliente:
    def __init__(self, endereco: str):
        self.endereco = endereco
        self.contas = []

    def adicionar_conta(self, conta: Conta):
        self.contas.append(conta)

    def realizar_transacao(self, conta: Conta, transacao: Transacao):
        transacao.registrar(conta)


class PessoaFisica(Cliente):
    def __init__(self, cpf: str, nome: str, data_nascimento: date, endereco: str):
        super().__init__(endereco)
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento


# ===================== SISTEMA / MENU =====================

class Banco:
    def __init__(self):
        self.clientes = []
        self.contas = []

    def buscar_cliente(self, cpf):
        for cliente in self.clientes:
            if cliente.cpf == cpf:
                return cliente
        return None

    def criar_cliente(self):
        cpf = input("CPF: ")
        if self.buscar_cliente(cpf):
            print("Cliente já existe.")
            return

        nome = input("Nome: ")
        data = input("Data nascimento (dd/mm/aaaa): ")
        endereco = input("Endereço: ")

        dia, mes, ano = map(int, data.split("/"))
        cliente = PessoaFisica(cpf, nome, date(ano, mes, dia), endereco)
        self.clientes.append(cliente)
        print("Cliente criado com sucesso.")

    def criar_conta(self):
        cpf = input("CPF do cliente: ")
        cliente = self.buscar_cliente(cpf)

        if not cliente:
            print("Cliente não encontrado.")
            return

        numero = len(self.contas) + 1
        conta = ContaCorrente(cliente, numero)
        cliente.adicionar_conta(conta)
        self.contas.append(conta)
        print("Conta criada com sucesso.")

    def listar_contas(self):
        for conta in self.contas:
            print(f"""
Agência: {conta.agencia}
Conta: {conta.numero}
Titular: {conta.cliente.nome}
Saldo: R$ {conta.saldo():.2f}
""")

    def menu(self):
        while True:
            print("""
=========== MENU ===========
[d] Depositar
[s] Sacar
[e] Extrato
[nc] Nova conta
[nu] Novo cliente
[lc] Listar contas
[q] Sair
""")

            opcao = input("=> ").lower()

            if opcao == "nu":
                self.criar_cliente()

            elif opcao == "nc":
                self.criar_conta()

            elif opcao in ("d", "s", "e"):
                cpf = input("CPF do cliente: ")
                cliente = self.buscar_cliente(cpf)

                if not cliente or not cliente.contas:
                    print("Cliente ou conta não encontrada.")
                    continue

                conta = cliente.contas[0]

                if opcao == "d":
                    valor = float(input("Valor: "))
                    cliente.realizar_transacao(conta, Deposito(valor))

                elif opcao == "s":
                    valor = float(input("Valor: "))
                    cliente.realizar_transacao(conta, Saque(valor))

                elif opcao == "e":
                    print("=== EXTRATO ===")
                    for t in conta.historico.transacoes:
                        print(f"{t.__class__.__name__}: R$ {t.valor:.2f}")
                    print(f"Saldo: R$ {conta.saldo():.2f}")

            elif opcao == "lc":
                self.listar_contas()

            elif opcao == "q":
                break

            else:
                print("Opção inválida.")


# ===================== EXECUÇÃO =====================

if __name__ == "__main__":
    banco = Banco()
    banco.menu()
