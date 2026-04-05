# models.py
# Definição das classes e modelos de dados do sistema
# Autor: Thaliandra Marques Gomes
# Data: 2026

from datetime import datetime
import json

class Usuario:
    """Classe que representa um aluno do curso de redes"""
    
    def __init__(self, id=None, nome=None, email=None, senha=None):
        """
        Construtor da classe Usuario
        :param id: Identificador único do usuário
        :param nome: Nome completo do aluno
        :param email: Email do aluno (único)
        :param senha: Senha de acesso
        """
        self.id = id
        self.nome = nome
        self.email = email
        self.senha = senha
        self.data_cadastro = datetime.now()
        self.progresso_total = 0  # Porcentagem total do curso concluída
        self.pontuacao_geral = 0  # Média das pontuações nos quizzes
        self.ultimo_acesso = None
        
    def to_dict(self):
        """Converte o objeto para dicionário (útil para JSON)"""
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'data_cadastro': self.data_cadastro.strftime('%d/%m/%Y %H:%M'),
            'progresso_total': self.progresso_total,
            'pontuacao_geral': self.pontuacao_geral
        }


class Modulo:
    """Classe que representa um módulo do curso de redes de computadores"""
    
    def __init__(self, id=None, titulo=None, descricao=None, ordem=None):
        """
        Construtor da classe Modulo
        :param id: Identificador do módulo
        :param titulo: Título do módulo
        :param descricao: Descrição breve do conteúdo
        :param ordem: Ordem de exibição do módulo
        """
        self.id = id
        self.titulo = titulo
        self.descricao = descricao
        self.ordem = ordem
        self.conteudo_texto = ""  # Conteúdo HTML do módulo
        self.video_url = ""  # URL do vídeo do YouTube
        self.duracao_estimada = ""  # Ex: "45 min"
        self.dificuldade = ""  # Fácil, Médio, Difícil
        self.palavras_chave = ""  # Palavras-chave para busca
        
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'ordem': self.ordem,
            'duracao_estimada': self.duracao_estimada,
            'dificuldade': self.dificuldade
        }


class Quiz:
    """Classe para gerenciar os quizzes interativos do curso"""
    
    def __init__(self, id=None, modulo_id=None):
        """
        Construtor da classe Quiz
        :param id: Identificador do quiz
        :param modulo_id: ID do módulo ao qual o quiz pertence
        """
        self.id = id
        self.modulo_id = modulo_id
        self.perguntas = []  # Lista de objetos Pergunta
        
    def adicionar_pergunta(self, pergunta):
        """Adiciona uma pergunta ao quiz"""
        self.perguntas.append(pergunta)
        
    def calcular_pontuacao(self, respostas):
        """
        Calcula a pontuação baseado nas respostas do aluno
        :param respostas: Lista de respostas do aluno
        :return: Dicionário com estatísticas do quiz
        """
        acertos = 0
        for i, pergunta in enumerate(self.perguntas):
            if i < len(respostas) and respostas[i] == pergunta.resposta_correta:
                acertos += 1
        
        total = len(self.perguntas)
        percentual = (acertos / total) * 100 if total > 0 else 0
        
        return {
            'acertos': acertos,
            'total': total,
            'percentual': percentual,
            'aprovado': percentual >= 70  # Aprovado com 70% ou mais
        }


class Pergunta:
    """Classe para cada pergunta do quiz"""
    
    def __init__(self, texto, opcoes, resposta_correta, explicacao=""):
        """
        Construtor da classe Pergunta
        :param texto: Texto da pergunta
        :param opcoes: Dicionário com as opções (A, B, C, D)
        :param resposta_correta: Letra da resposta correta
        :param explicacao: Explicação da resposta
        """
        self.texto = texto
        self.opcoes = opcoes  # Ex: {'A': 'Opção A', 'B': 'Opção B', ...}
        self.resposta_correta = resposta_correta
        self.explicacao = explicacao


class Simulacao:
    """Classe para simulações práticas de redes"""
    
    def __init__(self, id=None, modulo_id=None, titulo=None, tipo=None):
        """
        Construtor da classe Simulacao
        :param id: Identificador da simulação
        :param modulo_id: ID do módulo relacionado
        :param titulo: Título da simulação
        :param tipo: Tipo de simulação (topologia, protocolo, configuracao)
        """
        self.id = id
        self.modulo_id = modulo_id
        self.titulo = titulo
        self.tipo = tipo
        self.descricao = ""  # Descrição da simulação
        self.configuracao = {}  # Configuração específica em JSON
        self.cenario = ""  # Cenário a ser simulado
        
    def criar_simulacao_topologia(self, dispositivos, conexoes):
        """
        Cria uma simulação de topologia de rede
        :param dispositivos: Lista de dispositivos disponíveis
        :param conexoes: Lista de conexões possíveis
        """
        self.configuracao = {
            'tipo': 'topologia',
            'dispositivos': dispositivos,
            'conexoes': conexoes,
            'objetivo': 'Monte a topologia correta arrastando os dispositivos'
        }
        
    def criar_simulacao_protocolo(self, protocolo, etapas):
        """
        Cria uma simulação de funcionamento de protocolo
        :param protocolo: Nome do protocolo
        :param etapas: Lista de etapas do protocolo
        """
        self.configuracao = {
            'tipo': 'protocolo',
            'protocolo': protocolo,
            'etapas': etapas,
            'objetivo': 'Visualize o funcionamento passo a passo'
        }


class ProgressoAluno:
    """Classe para acompanhar o progresso individual do aluno"""
    
    def __init__(self, usuario_id, modulo_id):
        """
        Construtor da classe ProgressoAluno
        :param usuario_id: ID do usuário
        :param modulo_id: ID do módulo
        """
        self.usuario_id = usuario_id
        self.modulo_id = modulo_id
        self.quiz_concluido = False
        self.simulacao_concluida = False
        self.pontuacao_quiz = 0
        self.tentativas_quiz = 0
        self.tempo_estudo = 0  # Tempo em minutos
        self.data_inicio = datetime.now()
        self.data_conclusao = None
        self.anotacoes = []  # Lista de anotações do aluno
        
    def registrar_tentativa_quiz(self, pontuacao):
        """
        Registra uma tentativa de quiz
        :param pontuacao: Pontuação obtida
        """
        self.tentativas_quiz += 1
        if pontuacao > self.pontuacao_quiz:
            self.pontuacao_quiz = pontuacao
        if pontuacao >= 70:  # 70% para considerar concluído
            self.quiz_concluido = True
            self.data_conclusao = datetime.now()
            
    def adicionar_anotacao(self, texto):
        """
        Adiciona uma anotação do aluno
        :param texto: Texto da anotação
        """
        self.anotacoes.append({
            'texto': texto,
            'data': datetime.now().strftime('%d/%m/%Y %H:%M')
        })


class ConteudoRedes:
    """Classe com conteúdo específico de redes de computadores"""
    
    # Modelo OSI - 7 camadas
    MODELO_OSI = {
        7: {
            'nome': 'Aplicação',
            'descricao': 'Interface com aplicativos do usuário (HTTP, FTP, SMTP)',
            'exemplo': 'Navegador web, cliente de email'
        },
        6: {
            'nome': 'Apresentação',
            'descricao': 'Tradução, compressão e criptografia de dados',
            'exemplo': 'SSL/TLS, JPEG, ASCII'
        },
        5: {
            'nome': 'Sessão',
            'descricao': 'Controle de diálogo e sincronização entre aplicações',
            'exemplo': 'NetBIOS, RPC'
        },
        4: {
            'nome': 'Transporte',
            'descricao': 'Controle de fluxo, confiabilidade e correção de erros',
            'exemplo': 'TCP, UDP'
        },
        3: {
            'nome': 'Rede',
            'descricao': 'Roteamento e endereçamento lógico (IP)',
            'exemplo': 'IP, ICMP, roteadores'
        },
        2: {
            'nome': 'Enlace',
            'descricao': 'Endereçamento físico e acesso ao meio',
            'exemplo': 'Ethernet, MAC, switches'
        },
        1: {
            'nome': 'Física',
            'descricao': 'Transmissão de bits pelo meio físico',
            'exemplo': 'Cabos, fibra óptica, hubs'
        }
    }
    
    # Classes de endereço IP
    CLASSES_IP = {
        'A': {
            'faixa': '1.0.0.0 - 126.255.255.255',
            'mascara': '255.0.0.0',
            'bits_rede': 8,
            'bits_host': 24,
            'hosts': 16777214,
            'uso': 'Grandes redes (governos, grandes empresas)'
        },
        'B': {
            'faixa': '128.0.0.0 - 191.255.255.255',
            'mascara': '255.255.0.0',
            'bits_rede': 16,
            'bits_host': 16,
            'hosts': 65534,
            'uso': 'Redes médias (universidades, empresas médias)'
        },
        'C': {
            'faixa': '192.0.0.0 - 223.255.255.255',
            'mascara': '255.255.255.0',
            'bits_rede': 24,
            'bits_host': 8,
            'hosts': 254,
            'uso': 'Pequenas redes (escritórios, residências)'
        },
        'D': {
            'faixa': '224.0.0.0 - 239.255.255.255',
            'descricao': 'Multicast',
            'uso': 'Transmissão para múltiplos hosts'
        },
        'E': {
            'faixa': '240.0.0.0 - 255.255.255.255',
            'descricao': 'Experimental',
            'uso': 'Pesquisa e desenvolvimento'
        }
    }
    
    # Endereços IP privados (RFC 1918)
    IPS_PRIVADOS = {
        'Classe A': '10.0.0.0 - 10.255.255.255',
        'Classe B': '172.16.0.0 - 172.31.255.255',
        'Classe C': '192.168.0.0 - 192.168.255.255'
    }
    
    # Protocolos comuns e suas portas
    PROTOCOLOS = {
        'HTTP': {
            'porta': 80,
            'descricao': 'Protocolo de transferência de hipertexto',
            'camada': 'Aplicação',
            'uso': 'Navegação web'
        },
        'HTTPS': {
            'porta': 443,
            'descricao': 'HTTP seguro com SSL/TLS',
            'camada': 'Aplicação',
            'uso': 'Navegação segura (bancos, compras)'
        },
        'FTP': {
            'porta': 21,
            'descricao': 'File Transfer Protocol',
            'camada': 'Aplicação',
            'uso': 'Transferência de arquivos'
        },
        'SSH': {
            'porta': 22,
            'descricao': 'Secure Shell',
            'camada': 'Aplicação',
            'uso': 'Acesso remoto seguro'
        },
        'DNS': {
            'porta': 53,
            'descricao': 'Domain Name System',
            'camada': 'Aplicação',
            'uso': 'Resolução de nomes'
        },
        'DHCP': {
            'porta': 67,
            'descricao': 'Dynamic Host Configuration Protocol',
            'camada': 'Aplicação',
            'uso': 'Configuração automática de IP'
        },
        'SMTP': {
            'porta': 25,
            'descricao': 'Simple Mail Transfer Protocol',
            'camada': 'Aplicação',
            'uso': 'Envio de emails'
        },
        'POP3': {
            'porta': 110,
            'descricao': 'Post Office Protocol',
            'camada': 'Aplicação',
            'uso': 'Recebimento de emails'
        },
        'IMAP': {
            'porta': 143,
            'descricao': 'Internet Message Access Protocol',
            'camada': 'Aplicação',
            'uso': 'Sincronização de emails'
        },
        'TCP': {
            'descricao': 'Transmission Control Protocol',
            'camada': 'Transporte',
            'caracteristicas': 'Orientado à conexão, confiável'
        },
        'UDP': {
            'descricao': 'User Datagram Protocol',
            'camada': 'Transporte',
            'caracteristicas': 'Não orientado à conexão, rápido'
        },
        'ICMP': {
            'descricao': 'Internet Control Message Protocol',
            'camada': 'Rede',
            'uso': 'Testes de conectividade (ping)'
        }
    }
    
    # Topologias de rede
    TOPOLOGIAS = {
        'Estrela': {
            'descricao': 'Todos os dispositivos conectados a um ponto central',
            'vantagens': ['Fácil gerenciamento', 'Falha de um cabo não afeta os outros'],
            'desvantagens': ['Se o ponto central falha, toda a rede para'],
            'uso': 'Redes locais modernas'
        },
        'Barramento': {
            'descricao': 'Todos os dispositivos conectados a um único cabo',
            'vantagens': ['Simples e econômica'],
            'desvantagens': ['Colisões de dados', 'Dificuldade para identificar falhas'],
            'uso': 'Redes antigas com cabo coaxial'
        },
        'Anel': {
            'descricao': 'Dispositivos conectados em um círculo',
            'vantagens': ['Tráfego organizado', 'Sem colisões'],
            'desvantagens': ['Falha de um dispositivo afeta toda a rede'],
            'uso': 'Redes Token Ring, FDDI'
        },
        'Malha': {
            'descricao': 'Múltiplas conexões redundantes entre dispositivos',
            'vantagens': ['Alta confiabilidade', 'Múltiplos caminhos'],
            'desvantagens': ['Alto custo', 'Configuração complexa'],
            'uso': 'Backbones de internet, redes críticas'
        },
        'Híbrida': {
            'descricao': 'Combinação de duas ou mais topologias',
            'vantagens': ['Flexível', 'Adaptável a necessidades específicas'],
            'desvantagens': ['Complexa de implementar'],
            'uso': 'Redes empresariais complexas'
        }
    }
