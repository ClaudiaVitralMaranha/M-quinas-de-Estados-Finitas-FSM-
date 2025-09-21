from abc import ABC, abstractmethod

#Interface de Estado -> todos os objetos compartilham uma interface comum: uma classe abstrata chamada State
class State(ABC):
    @abstractmethod
    def execute(self, troll):
        pass

class StateRunAway(State):
    def execute(self, troll):
        if troll.esta_a_salvo():
            troll.muda_de_estado(StateSleep())
        else:
            troll.foge_do_inimigo()

class StateSleep(State):
    def execute(self, troll):
        if troll.esta_acordado():
            troll.muda_de_estado(StateRunAway())
        else:
            troll.dorme()

class Troll:
    def __init__(self):
        self.saude = 85
        self.sono = 0
        self.estado_atual = StateSleep()

    def update(self):
        self.estado_atual.execute(self)

    def muda_de_estado(self, novo_estado):
        self.estado_atual = novo_estado

    def mudanca_estado(self):
        if (self.saude >60 and self.sono <50):
            self.muda_de_estado(StateRunAway())
        elif (self.saude <80 and self.sono <95):
            self.muda_de_estado(StateSleep())
        else:
            self.muda_de_estado(StateRunAway())

    def esta_a_salvo(self):
        return False
    
    def esta_acordado(self):
        return True
    
    def foge_do_inimigo(self):
        print("O troll esta fugindo do inimigo")
        return True

    def dorme(self):
        print("Troll esta com sono")
        return True

troll = Troll()
troll.update()
troll.mudanca_estado()
troll.update()
