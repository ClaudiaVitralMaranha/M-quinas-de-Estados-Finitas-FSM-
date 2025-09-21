from abc import ABC, abstractmethod   #permite criar classes abstratas
from dataclasses import dataclass     #facilita a criação de classes de dados
from typing import Dict                #tipagem para clareza
from typing import Any          
import heapq                            #usado como fila de prioridade para mensagens atrasadas
import time                             #controla despachos temporizados

# Base de Entidades 
class BaseGameEntity(ABC):                          
    _novo_id_identidade = 0         #contador global de IDs

    def __init__(self, id_entidade=None):       #atribuem Ids unicos e garantem que não sejam reutilizados
        if id_entidade is None:
            id_entidade = BaseGameEntity._novo_id_identidade
        self._set_id(id_entidade)

    def _set_id(self, valor):
        if valor < BaseGameEntity._novo_id_identidade:
            raise ValueError("O id já foi usado")
        self._ID = valor
        BaseGameEntity._novo_id_identidade = valor + 1

    @abstractmethod         #metodo abstrato que todas entidades devem implementar
    def update(self):
        pass

    @property                       
    def ID(self):               #retorna o identificador da entidade
        return self._ID
    
    # Todas as entidades devem implementar handle_message que retorna bool
    @abstractmethod
    def handle_message(self, telegram) -> bool:
        pass

#  Mensagens 
@dataclass(order=True)

class Telegram:             #uma mensagem entre as entidades
    dispatch_time: float    #quando deve ser entregue
    sender: int             #IDs dos agentes
    receiver: int
    mensagem: int           #codigo da mensagem
    extra_info: Any = None  #dados adicionais   

    def __str__(self):          #escreve a mensagem
        return f"Enviador {self.sender}, Recebedor {self.receiver}, Mensagem {self.mensagem}, Tempo {self.dispatch_time}, Info {self.extra_info}"

class Mensagem:
    HI_HONEY_IM_HOME = 1        #Define códigos de mensagem para evitar numeros magicos
    STEW_READY = 2

# Estados 
class State(ABC):          #Todo estado precisa ter enter, execute, exit e on_message
    @abstractmethod
    def enter(self, entity): pass    #logica ao entrar no estado

    @abstractmethod
    def execute(self, entity): pass   #logica principal executada a cada atualização

    @abstractmethod
    def exit(self, entity): pass        #limpeza ao sair

    # Novo método para lidar com mensagens
    @abstractmethod                         #tratamento de mensagens recebidas
    def on_message(self, entity, telegram: Telegram) -> bool: pass

#Estados do Miner
class EnterMineAndDigForNugget(State):
    def enter(self, miner): 
        if miner.localizacao != "Mina de Ouro":   #muda a localização para a mina de ouro
            print("Indo para a mina de ouro")
            miner.change_location("Mina de Ouro")

    def execute(self, miner):                   #incrementa ouro, sede e cansaço e decide trocar de estado: vai ao banco se estiver com os bolsos cheios, ou beber se tiver com sede
        miner.quant_ouro += 1
        miner.cansaco += 1
        miner.sede += 1
        print(f"Cavando... ouro={miner.quant_ouro}, sede={miner.sede}")
        if miner.quant_ouro > 3:
            print("Bolsos cheios, indo ao banco")
            miner.state_machine.change_state(VisitBankAndDepositGold())
        elif miner.sede > 4:
            miner.state_machine.change_state(QuenchThirst())

    def exit(self, miner):
        print("Saindo da mina de ouro")

    def on_message(self, miner, telegram: Telegram) -> bool:
        # Este estado não processa mensagens
        return False

class VisitBankAndDepositGold(State):
    def enter(self, miner):
        print("Indo ao banco depositar ouro")

    def execute(self, miner):                   #deposita ouro no banco e retorna para mineirar
        miner.dinheiroBanco += miner.quant_ouro
        print(f"Depositando {miner.quant_ouro} ouro. Total no banco={miner.dinheiroBanco}")
        miner.quant_ouro = 0
        miner.state_machine.change_state(EnterMineAndDigForNugget())

    def exit(self, miner):
        print("Saindo do banco")

    def on_message(self, miner, telegram: Telegram) -> bool:
        return False

class QuenchThirst(State):
    def enter(self, miner):
        print("Indo para o bar beber uísque")

    def execute(self, miner):
        miner.sede = 0
        print("Sede saciada!")
        miner.state_machine.change_state(EnterMineAndDigForNugget())

    def exit(self, miner):
        print("Saindo do bar")

    def on_message(self, miner, telegram: Telegram) -> bool:
        return False
    
class GoHomeAndSleepTilRested(State):
    def enter(self, miner):
        if miner.localizacao != "Casa":
            print(f"\nMiner {miner.ID}: Indo para casa")
            miner.change_location("Casa")
            # Notifica a esposa que chegou
            dispatcher.dispatch_message(
                sender_id=miner.ID,
                receiver_id=elsa.ID,
                mensagem=Mensagem.HI_HONEY_IM_HOME,
                delay=0
            )

    def execute(self, miner):
        print(f"Miner {miner.ID} descansando...")           
        miner.cansaco = 0                           #
        # Depois de descansar, vai minerar novamente
        miner.state_machine.change_state(EnterMineAndDigForNugget())

    def exit(self, miner):
        print(f"Miner {miner.ID} saiu de casa descansado.")

    def on_message(self, miner, telegram: Telegram) -> bool:
        if telegram.mensagem == Mensagem.STEW_READY:
            current_time = time.time()
            print(f"\nMensagem tratada por Miner {miner.ID} em {current_time}")
            print(f"Miner {miner.ID}: Okai, estou indo'!")
            miner.state_machine.change_state(EatStew())
            return True
        return False
# Estado da Elsa
# Estado fictício EatStew para o exemplo
class EatStew(State):
    def enter(self, miner):
        print(f"Miner {miner.ID}: Comendo o jantar...")

    def execute(self, miner):
        # Depois de comer, volta para minerar
        miner.state_machine.change_state(EnterMineAndDigForNugget())

    def exit(self, miner):
        print(f"Miner {miner.ID} terminou de comer.")

    def on_message(self, miner, telegram: Telegram) -> bool:
        return False


class CookStew(State):
    def enter(self, wife):
        print(f"Elsa {wife.ID}: Começando a cozinhar o jantar")
        wife.cooking = True  # Marca que está cozinhando

    def execute(self, wife):
        pass  # Aqui você pode colocar lógica de tempo de cozimento se quiser

    def exit(self, wife):
        wife.cooking = False  # Sai do estado de cozinhar

    def on_message(self, wife, telegram: Telegram) -> bool:
        if telegram.mensagem == Mensagem.STEW_READY:
            current_time = time.time()
            print(f"\nMensagem recebida por Elsa {wife.ID} em {current_time}")
            print(f"Elsa {wife.ID}: Refeição pronta, vamos comer")

            # Notifica o miner que o jantar está pronto
            dispatcher.dispatch_message(
                sender_id=wife.ID,
                receiver_id=miner.ID,  # supondo que seja o Miner Bob
                mensagem=Mensagem.STEW_READY,
                delay=0  # envio imediato
            )

            # Sai do estado de cozinhar e volta para tarefas domésticas
            wife.state_machine.change_state(DoHouseWork())
            wife.cooking = False
            return True
        return False

class DoHouseWork(State):
    def enter(self, wife):
        print(f"Elsa {wife.ID}: Fazendo tarefas domésticas")

    def execute(self, wife):
        pass

    def exit(self, wife):
        print(f"Elsa {wife.ID}: Terminou tarefas domésticas")

    def on_message(self, wife, telegram: Telegram) -> bool:
        return False


class GlobalMinerState(State):   #variavel global esta latente a todo o processo
    def enter(self, miner): pass

    def execute(self, miner):
        if miner.sede > 12:
            print(f"{miner.localizacao}: Muita sede detectada!")
            miner.state_machine.change_state(QuenchThirst())

    def exit(self, miner): pass

    def on_message(self, miner, telegram: Telegram) -> bool:
        return False

class WifesGlobalState(State):
    def enter(self, wife):
        pass  # Nada acontece ao entrar neste estado

    def execute(self, wife):
        pass  # Pode colocar lógica global da esposa aqui, se desejar

    def exit(self, wife):
        pass  # Nada acontece ao sair deste estado

    def on_message(self, wife, telegram: Telegram) -> bool:
        if telegram.mensagem == Mensagem.HI_HONEY_IM_HOME:
            print(f"\nMensagem recebida por Elsa {wife.ID}!")
            print("Elsa: Oi querida, deixe-me fazer um delicioso ensopado caipira para vc")
            # Troca de estado para cozinhar
            wife.state_machine.change_state(CookStew())
            return True
        return False

#  Máquina de Estados
class StateMachine:
    def __init__(self, owner, estado_inicial: State, estado_global: State = None):
        self.owner = owner                  #entidade dona da maquina de estados, ex: minerador
        self.estado_atual = estado_inicial      #estado inicial -> no qual a entidade começa
        self.estado_previo = None               #estado anterior, para permitir reverter
        self.estado_global = estado_global     #estado que roda sempre, independente do atual (executado junto com o atual)
        if self.estado_atual:
            self.estado_atual.enter(self.owner)  #executar a logica de entrada

    def update(self):                   #metodo chamado a cada rodança do jogo para atualizar o comportamento
        if self.estado_global:                          #Executa primiero o estado global(se existir) - observa condições gerais
            self.estado_global.execute(self.owner)
        if self.estado_atual:                           #contem o comportamento principal
            self.estado_atual.execute(self.owner)

    def change_state(self, novo_estado):            #troca o estado ativo por outro
        if not novo_estado: return
        self.estado_previo = self.estado_atual    #salva o estado atual como o estado anterior, para possivel reversão
        self.estado_atual.exit(self.owner)          #logica de saida
        self.estado_atual = novo_estado             #define novo estado como ativo
        self.estado_atual.enter(self.owner)            #chama enter do novo estado para mandar a entrada

    def revert_to_previous_state(self):             #volta para o estado anterior salvo
        if self.estado_previo:                         #Se tiver um estado anterior, chama o metodo para voltar a ele
            self.change_state(self.estado_previo)

    # Método para lidar com mensagens
    def handle_message(self, telegram: Telegram) -> bool:   #Lida com messagens recebidas(telegram), retorna true se alguem processou
        if self.estado_atual and self.estado_atual.on_message(self.owner, telegram):    #tenta passar a msg para o estado atual
            return True
        if self.estado_global and self.estado_global.on_message(self.owner, telegram): #tenta o estado global
            return True
        return False                #Ninguem processou retorna false

#  Miner e Elsa
class Miner(BaseGameEntity):                #herda de BaseGameEntity
    def __init__(self, id_entidade=None): #chama o construtor
        super().__init__(id_entidade)
        self.localizacao = "Casa"
        self.quant_ouro = 0
        self.dinheiroBanco = 0
        self.sede = 0
        self.cansaco = 0
        self.state_machine = StateMachine(          #cria uma maquina de estados
            owner=self,                             #minerador
            estado_inicial=EnterMineAndDigForNugget(),      #estadinicial -> cavando a mina
            estado_global=GlobalMinerState()                #estado global: estado sempre ativo -> sede extrema
        )

    def change_location(self, nova_localizacao):     #mudar de localização
        self.localizacao = nova_localizacao

    def update(self):
        self.sede += 1
        self.cansaco += 1
        self.state_machine.update()  #chama o update da maquina de estados para executar o comportamento do estado atual e global

    def handle_message(self, telegram: Telegram) -> bool:   #Recebe um Telegram
        
        if telegram.mensagem == Mensagem.STEW_READY: #se a mensagem e esta, imprime
            print("Miner: O jantar está pronto!")
        return self.state_machine.handle_message(telegram)    #encaminha o telegram para a maquina de estados para que o estado ativo ou global processe

class Elsa(BaseGameEntity):
    def update(self): pass

    def handle_message(self, telegram: Telegram) -> bool:
        if telegram.mensagem == Mensagem.HI_HONEY_IM_HOME:
            print("Elsa: Vou tirar o jantar do fogão.")
        return True

# Gerenciador de Entidades 
class EntityManager:                                        #gerenciador geral de entidades, permitindo cadastrar, buscar e remover entidades por meio de seus IDs
    def __init__(self):
        self.entities: Dict[int, BaseGameEntity] = {}       #dicionario vazio que armazenará as entidades

    def register_entity(self, entity: BaseGameEntity):      #registra a entidade, entity.ID é usado para identificar de forma unica a entidade no dicionario
        self.entities[entity.ID] = entity

    def get_entity_from_id(self, entity_id: int):           #busca a entidade pelo seu ID
        return self.entities.get(entity_id)

    def remove_entity(self, entity: BaseGameEntity):        #remove a entidade 
        if entity.ID in self.entities:
            del self.entities[entity.ID]

#  Message Dispatcher
class MessageDispatcher:                #entregar msg, podendo ser imediato ou demorar um delta de tempo
    def __init__(self, entity_manager: EntityManager):
        self.entity_manager = entity_manager                #localizar as entidades pelo ID
        self.priority_queue = []  # heap para mensagens atrasadas -> fila de prioridade, para armazenar as msg que devem ser entregues com atraso

    def dispatch_message(self, sender_id: int, receiver_id: int, mensagem: int, delay: float = 0, extra_info=None):
        receiver = self.entity_manager.get_entity_from_id(receiver_id)  #achar quem vai receber a msg
        if not receiver:
            print(f"Entidade com ID {receiver_id} não encontrada.")   #se nao achar mostra msg de erro e interrompe o envio
            return

        current_time = time.time()   #tempo atual
        dispatch_time = current_time + delay        #calcula quando vai ser enteregada com o atraso

        telegram = Telegram(dispatch_time, sender_id, receiver_id, mensagem, extra_info) #Todas as informações da msg

        if delay <= 0:
            self._discharge(receiver, telegram) #se nao tem atraso, entrega a msg agora com discharge
        else:                                       #caso contrario, guarda na fila de prioridade para entregar depois
            heapq.heappush(self.priority_queue, telegram)

    def _discharge(self, receiver, telegram: Telegram):     #entrega a msg
        receiver.handle_message(telegram)

    def dispatch_delayed_messages(self):
        current_time = time.time()
        while self.priority_queue and self.priority_queue[0].dispatch_time <= current_time:
            telegram = heapq.heappop(self.priority_queue)           #removea mensagem do heap 
            receiver = self.entity_manager.get_entity_from_id(telegram.receiver) #bsuca a receptor 
            if receiver:                                    #se o receptor existe entrega usando _discharge
                self._discharge(receiver, telegram)

entity_manager = EntityManager()
dispatcher = MessageDispatcher(entity_manager)

miner = Miner()
elsa = Elsa()

miner.update()
miner.update()
miner.update()
miner.update

