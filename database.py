# database.py
# Configuração do banco de dados SQLite para o curso de redes
# Autor: Thaliandra Marques Gomes
# Data: 2026

import sqlite3
from datetime import datetime
import json
from pathlib import Path

try:
    from .models import ConteudoRedes
except ImportError:
    from models import ConteudoRedes

class Database:
    """
    Classe responsável por toda a comunicação com o banco de dados SQLite
    Gerencia usuários, módulos, quizzes, simulações e progresso dos alunos
    """
    
    def __init__(self):
        """Inicializa a conexão com o banco de dados e cria as tabelas"""

        self.base_dir = Path(__file__).resolve().parent
        self.instance_dir = self.base_dir / 'instancias'
        self.instance_dir.mkdir(exist_ok=True)

        # check_same_thread=False permite usar a mesma conexão em múltiplas threads
        self.conn = sqlite3.connect(self.instance_dir / 'curso_redes.db', check_same_thread=False)
        
        # Configura o row_factory para acessar colunas por nome
        self.conn.row_factory = sqlite3.Row
        
        self.cursor = self.conn.cursor()
        
        # Cria as tabelas necessárias
        self.criar_tabelas()
        
        # Insere o conteúdo inicial do curso
        self.inserir_conteudo_inicial()
        self.sincronizar_videos_locais()
    
    def criar_tabelas(self):
        """
        Cria todas as tabelas necessárias para o funcionamento do sistema
        Estrutura normalizada para evitar redundância de dados
        """
        
        # Tabela de usuários - armazena dados dos alunos
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL,
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                progresso_total INTEGER DEFAULT 0,
                pontuacao_geral INTEGER DEFAULT 0,
                ultimo_acesso TIMESTAMP,
                tipo_usuario TEXT DEFAULT 'aluno'
            )
        ''')
        
        # Tabela de módulos - conteúdo do curso
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS modulos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT,
                ordem INTEGER,
                conteudo_texto TEXT,
                video_url TEXT,
                duracao_estimada TEXT,
                dificuldade TEXT,
                palavras_chave TEXT
            )
        ''')
        
        # Tabela de quizzes - perguntas dos módulos
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                modulo_id INTEGER,
                pergunta TEXT NOT NULL,
                opcao_a TEXT,
                opcao_b TEXT,
                opcao_c TEXT,
                opcao_d TEXT,
                resposta_correta CHAR(1),
                explicacao TEXT,
                FOREIGN KEY (modulo_id) REFERENCES modulos (id)
            )
        ''')
        
        # Tabela de simulações - atividades práticas
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS simulacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                modulo_id INTEGER,
                titulo TEXT,
                descricao TEXT,
                tipo TEXT,
                configuracao TEXT,
                FOREIGN KEY (modulo_id) REFERENCES modulos (id)
            )
        ''')
        
        # Tabela de progresso do aluno - acompanhamento individual
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS progresso_aluno (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                modulo_id INTEGER,
                quiz_concluido BOOLEAN DEFAULT 0,
                simulacao_concluida BOOLEAN DEFAULT 0,
                pontuacao_quiz INTEGER DEFAULT 0,
                tentativas_quiz INTEGER DEFAULT 0,
                data_inicio TIMESTAMP,
                data_conclusao TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
                FOREIGN KEY (modulo_id) REFERENCES modulos (id),
                UNIQUE(usuario_id, modulo_id)
            )
        ''')
        
        # Tabela de anotações - notas pessoais dos alunos
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS anotacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                modulo_id INTEGER,
                texto TEXT,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
                FOREIGN KEY (modulo_id) REFERENCES modulos (id)
            )
        ''')
        
        self.conn.commit()
        print(" Tabelas criadas com sucesso!")
    
    def inserir_conteudo_inicial(self):
        """
        Insere o conteúdo inicial do curso baseado no modelo OSI e TCP/IP
        Utiliza a classe ConteudoRedes para obter as informações
        """
        
        # Verifica se já existem módulos cadastrados
        self.cursor.execute("SELECT COUNT(*) FROM modulos")
        if self.cursor.fetchone()[0] > 0:
            print(" Conteúdo já existe no banco de dados")
            return
        
        print(" Inserindo conteúdo inicial do curso...")
        
        # ============================================
        # MÓDULO 1: Introdução às Redes de Computadores
        # ============================================
        modulo1_id = self.inserir_modulo(
            titulo="Introdução às Redes de Computadores",
            descricao="Conceitos fundamentais, história e evolução das redes",
            ordem=1,
            conteudo_texto=self.get_conteudo_introducao(),
            video_url="https://www.youtube.com/watch?v=sxp3jfaV7TA",
            duracao_estimada="45 min",
            dificuldade="Fácil",
            palavras_chave="redes, internet, comunicação, dados, teste"
        )
        
        # Quiz do Módulo 1
        quizzes_modulo1 = [
            {
                'pergunta': 'O que é uma rede de computadores?',
                'opcao_a': 'Um único computador conectado à internet',
                'opcao_b': 'Conjunto de dispositivos interconectados que compartilham recursos',
                'opcao_c': 'Apenas servidores de dados',
                'opcao_d': 'Cabos e conexões físicas',
                'resposta': 'B',
                'explicacao': 'Uma rede de computadores é um conjunto de dispositivos interconectados que podem compartilhar recursos e informações.'
            },
            {
                'pergunta': 'Qual foi a precursora da internet?',
                'opcao_a': 'ARPANET',
                'opcao_b': 'World Wide Web',
                'opcao_c': 'Ethernet',
                'opcao_d': 'TCP/IP',
                'resposta': 'A',
                'explicacao': 'A ARPANET, criada em 1969 pelo Departamento de Defesa dos EUA, é considerada a precursora da internet.'
            },
            {
                'pergunta': 'O que significa a sigla LAN?',
                'opcao_a': 'Large Area Network',
                'opcao_b': 'Local Area Network',
                'opcao_c': 'Long Area Network',
                'opcao_d': 'Light Area Network',
                'resposta': 'B',
                'explicacao': 'LAN significa Local Area Network (Rede Local), como a rede de uma empresa ou residência.'
            },
            {
                'pergunta': 'Qual a diferença entre WAN e LAN?',
                'opcao_a': 'WAN é maior que LAN',
                'opcao_b': 'LAN é mais rápida que WAN',
                'opcao_c': 'Ambas estão corretas',
                'opcao_d': 'Nenhuma das anteriores',
                'resposta': 'C',
                'explicacao': 'WAN (Wide Area Network) cobre áreas geográficas maiores que LAN (Local Area Network), e geralmente LAN tem maior velocidade.'
            }
        ]
        
        for quiz in quizzes_modulo1:
            self.inserir_quiz(modulo1_id, quiz)
        
        # ============================================
        # MÓDULO 2: Modelo OSI e TCP/IP
        # ============================================
        modulo2_id = self.inserir_modulo(
            titulo="Modelo OSI e Arquitetura TCP/IP",
            descricao="Compreendendo as 7 camadas do modelo OSI e a arquitetura TCP/IP",
            ordem=2,
            conteudo_texto=self.get_conteudo_modelo_osi(),
            video_url="https://www.youtube.com/watch?v=c5vfwNBbl4g",
            duracao_estimada="60 min",
            dificuldade="Médio",
            palavras_chave="OSI, TCP/IP, camadas, protocolos, encapsulamento"
        )
        
        # Quiz do Módulo 2
        quizzes_modulo2 = [
            {
                'pergunta': 'Quantas camadas possui o modelo OSI?',
                'opcao_a': '4 camadas',
                'opcao_b': '5 camadas',
                'opcao_c': '7 camadas',
                'opcao_d': '3 camadas',
                'resposta': 'C',
                'explicacao': 'O modelo OSI possui 7 camadas: Física, Enlace, Rede, Transporte, Sessão, Apresentação e Aplicação.'
            },
            {
                'pergunta': 'Qual camada do modelo OSI é responsável pelo roteamento?',
                'opcao_a': 'Camada de Transporte',
                'opcao_b': 'Camada de Rede',
                'opcao_c': 'Camada de Enlace',
                'opcao_d': 'Camada Física',
                'resposta': 'B',
                'explicacao': 'A camada de Rede (camada 3) é responsável pelo roteamento e endereçamento lógico.'
            },
            {
                'pergunta': 'O que significa TCP?',
                'opcao_a': 'Transmission Control Protocol',
                'opcao_b': 'Technical Control Protocol',
                'opcao_c': 'Transfer Control Protocol',
                'opcao_d': 'Transport Control Protocol',
                'resposta': 'A',
                'explicacao': 'TCP significa Transmission Control Protocol, protocolo orientado à conexão e confiável.'
            },
            {
                'pergunta': 'Qual a principal diferença entre TCP e UDP?',
                'opcao_a': 'TCP é mais rápido que UDP',
                'opcao_b': 'TCP é orientado à conexão, UDP não',
                'opcao_c': 'UDP é mais seguro que TCP',
                'opcao_d': 'Não há diferença',
                'resposta': 'B',
                'explicacao': 'TCP é orientado à conexão e garante entrega dos pacotes, enquanto UDP é não orientado e mais rápido.'
            }
        ]
        
        for quiz in quizzes_modulo2:
            self.inserir_quiz(modulo2_id, quiz)
        
        # ============================================
        # MÓDULO 3: Endereçamento IP e Sub-redes
        # ============================================
        modulo3_id = self.inserir_modulo(
            titulo="Endereçamento IP e Sub-redes",
            descricao="IPv4, IPv6, máscaras de sub-rede e cálculo de sub-redes",
            ordem=3,
            conteudo_texto=self.get_conteudo_enderecamento_ip(),
            video_url="https://www.youtube.com/watch?v=q65kHIvtWxg",
            duracao_estimada="75 min",
            dificuldade="Difícil",
            palavras_chave="IP, IPv4, IPv6, máscara, sub-rede, CIDR"
        )
        
        # Quiz do Módulo 3
        quizzes_modulo3 = [
            {
                'pergunta': 'Quantos bits tem um endereço IPv4?',
                'opcao_a': '16 bits',
                'opcao_b': '32 bits',
                'opcao_c': '64 bits',
                'opcao_d': '128 bits',
                'resposta': 'B',
                'explicacao': 'O endereço IPv4 possui 32 bits, divididos em 4 octetos de 8 bits cada.'
            },
            {
                'pergunta': 'Qual é a máscara de sub-rede padrão para classe C?',
                'opcao_a': '255.0.0.0',
                'opcao_b': '255.255.0.0',
                'opcao_c': '255.255.255.0',
                'opcao_d': '255.255.255.255',
                'resposta': 'C',
                'explicacao': 'A máscara padrão para classe C é 255.255.255.0, com 24 bits para rede e 8 para hosts.'
            },
            {
                'pergunta': 'O que significa o endereço 127.0.0.1?',
                'opcao_a': 'Gateway padrão',
                'opcao_b': 'Broadcast',
                'opcao_c': 'Localhost',
                'opcao_d': 'DNS primário',
                'resposta': 'C',
                'explicacao': '127.0.0.1 é o endereço de loopback, também conhecido como localhost - representa o próprio computador.'
            },
            {
                'pergunta': 'Quantos hosts pode ter uma rede classe C?',
                'opcao_a': '254',
                'opcao_b': '256',
                'opcao_c': '65534',
                'opcao_d': '16777214',
                'resposta': 'A',
                'explicacao': 'Uma rede classe C tem 8 bits para hosts: 2^8 = 256 endereços, menos rede e broadcast = 254 hosts.'
            }
        ]
        
        for quiz in quizzes_modulo3:
            self.inserir_quiz(modulo3_id, quiz)
        
        # ============================================
        # MÓDULO 4: Protocolos de Rede
        # ============================================
        modulo4_id = self.inserir_modulo(
            titulo="Protocolos de Rede e Serviços",
            descricao="HTTP, DNS, DHCP, FTP e outros protocolos essenciais",
            ordem=4,
            conteudo_texto=self.get_conteudo_protocolos(),
            video_url="https://www.youtube.com/watch?v=lIeDTWxSauo",
            duracao_estimada="60 min",
            dificuldade="Médio",
            palavras_chave="HTTP, DNS, DHCP, FTP, SMTP, protocolos"
        )
        
        # Quiz do Módulo 4
        quizzes_modulo4 = [
            {
                'pergunta': 'Qual a porta padrão do protocolo HTTP?',
                'opcao_a': '21',
                'opcao_b': '80',
                'opcao_c': '443',
                'opcao_d': '25',
                'resposta': 'B',
                'explicacao': 'HTTP utiliza a porta 80 por padrão. HTTPS utiliza a porta 443.'
            },
            {
                'pergunta': 'Para que serve o protocolo DNS?',
                'opcao_a': 'Enviar emails',
                'opcao_b': 'Transferir arquivos',
                'opcao_c': 'Resolver nomes para IPs',
                'opcao_d': 'Configurar IP automaticamente',
                'resposta': 'C',
                'explicacao': 'DNS (Domain Name System) converte nomes de domínio (ex: google.com) em endereços IP.'
            },
            {
                'pergunta': 'Qual protocolo é usado para acesso remoto seguro?',
                'opcao_a': 'FTP',
                'opcao_b': 'SSH',
                'opcao_c': 'SMTP',
                'opcao_d': 'DHCP',
                'resposta': 'B',
                'explicacao': 'SSH (Secure Shell) permite acesso remoto seguro com criptografia.'
            },
            {
                'pergunta': 'O que o protocolo DHCP faz?',
                'opcao_a': 'Configura IP automaticamente',
                'opcao_b': 'Envia emails',
                'opcao_c': 'Transfere arquivos',
                'opcao_d': 'Acessa páginas web',
                'resposta': 'A',
                'explicacao': 'DHCP (Dynamic Host Configuration Protocol) atribui automaticamente endereços IP e configurações de rede.'
            }
        ]
        
        for quiz in quizzes_modulo4:
            self.inserir_quiz(modulo4_id, quiz)
        
        # Simulação do Módulo 4 (Protocolos)
        self.inserir_simulacao(
            modulo_id=modulo4_id,
            titulo="Simulador de Protocolos",
            descricao="Visualize o funcionamento passo a passo dos principais protocolos de rede",
            tipo="protocolo",
            configuracao=json.dumps({
                'protocolos': ['HTTP', 'DNS', 'DHCP'],
                'cenarios': [
                    {
                        'nome': 'Acesso a um site (HTTP)',
                        'protocolo': 'HTTP',
                        'passos': [
                            'Cliente resolve DNS',
                            'Cliente envia requisição GET',
                            'Servidor processa requisição',
                            'Servidor responde com página HTML'
                        ]
                    },
                    {
                        'nome': 'Resolução de nome (DNS)',
                        'protocolo': 'DNS',
                        'passos': [
                            'Cliente pergunta: Qual IP de google.com?',
                            'Servidor DNS consulta sua base',
                            'Servidor responde: 142.250.218.78',
                            'Cliente armazena em cache'
                        ]
                    },
                    {
                        'nome': 'Configuração automática (DHCP)',
                        'protocolo': 'DHCP',
                        'passos': [
                            'Cliente envia DHCPDISCOVER',
                            'Servidor responde com DHCPOFFER',
                            'Cliente solicita IP com DHCPREQUEST',
                            'Servidor confirma com DHCPACK'
                        ]
                    }
                ]
            })
        )
        
        # ============================================
        # MÓDULO 5: Topologias de Rede
        # ============================================
        modulo5_id = self.inserir_modulo(
            titulo="Topologias de Rede",
            descricao="Estrela, barramento, anel, malha e topologias híbridas",
            ordem=5,
            conteudo_texto=self.get_conteudo_topologias(),
            video_url="https://www.youtube.com/watch?v=yiFNfhRtxvs",
            duracao_estimada="50 min",
            dificuldade="Fácil",
            palavras_chave="topologia, estrela, barramento, anel, malha"
        )
        
        # Quiz do Módulo 5
        quizzes_modulo5 = [
            {
                'pergunta': 'Na topologia estrela, o que acontece se o dispositivo central falhar?',
                'opcao_a': 'A rede continua funcionando',
                'opcao_b': 'Toda a rede para',
                'opcao_c': 'Apenas um dispositivo é afetado',
                'opcao_d': 'Os dispositivos se reconectam em anel',
                'resposta': 'B',
                'explicacao': 'Na topologia estrela, todos os dispositivos dependem do elemento central (switch/hub). Se ele falha, toda a rede para.'
            },
            {
                'pergunta': 'Qual topologia utiliza um único cabo como backbone?',
                'opcao_a': 'Estrela',
                'opcao_b': 'Anel',
                'opcao_c': 'Barramento',
                'opcao_d': 'Malha',
                'resposta': 'C',
                'explicacao': 'A topologia barramento utiliza um único cabo onde todos os dispositivos estão conectados.'
            },
            {
                'pergunta': 'Qual topologia oferece maior redundância e confiabilidade?',
                'opcao_a': 'Estrela',
                'opcao_b': 'Barramento',
                'opcao_c': 'Anel',
                'opcao_d': 'Malha',
                'resposta': 'D',
                'explicacao': 'A topologia malha oferece múltiplos caminhos entre os dispositivos, garantindo redundância.'
            }
        ]
        
        for quiz in quizzes_modulo5:
            self.inserir_quiz(modulo5_id, quiz)
        
        # Simulação do Módulo 5 (Topologias)
        self.inserir_simulacao(
            modulo_id=modulo5_id,
            titulo="Construtor de Topologias",
            descricao="Arraste e solte os dispositivos para criar diferentes topologias de rede",
            tipo="topologia",
            configuracao=json.dumps({
                'dispositivos': ['Switch', 'Roteador', 'Computador', 'Servidor', 'Hub', 'Impressora'],
                'topologias': [
                    {
                        'nome': 'Estrela',
                        'descricao': 'Todos conectados a um switch central',
                        'exemplo': ['Switch', 'Computador', 'Computador', 'Servidor']
                    },
                    {
                        'nome': 'Barramento',
                        'descricao': 'Todos em um único cabo',
                        'exemplo': ['Computador', 'Computador', 'Computador']
                    },
                    {
                        'nome': 'Anel',
                        'descricao': 'Dispositivos em círculo',
                        'exemplo': ['Computador', 'Computador', 'Computador', 'Computador']
                    },
                    {
                        'nome': 'Malha',
                        'descricao': 'Múltiplas conexões',
                        'exemplo': ['Roteador', 'Roteador', 'Roteador']
                    }
                ]
            })
        )
        
        self.conn.commit()
        print(" Conteúdo inicial inserido com sucesso!")

    def sincronizar_videos_locais(self):
        """
        Preenche apenas módulos sem vídeo definido usando os arquivos locais
        disponíveis em static/videos. Links já configurados, como YouTube, são
        preservados.
        """
        videos_dir = self.base_dir / 'static' / 'videos'
        if not videos_dir.exists():
            return

        arquivos = sorted(
            arquivo.name for arquivo in videos_dir.iterdir()
            if arquivo.is_file() and arquivo.suffix.lower() == '.mp4'
        )
        if not arquivos:
            return

        modulos = self.get_modulos()
        for indice, modulo in enumerate(modulos):
            if modulo['video_url']:
                continue

            video_url = f"/static/videos/{arquivos[indice % len(arquivos)]}"
            self.cursor.execute('''
                UPDATE modulos
                SET video_url = ?
                WHERE id = ?
            ''', (video_url, modulo['id']))

        self.conn.commit()
    
    def inserir_modulo(self, titulo, descricao, ordem, conteudo_texto, video_url, 
                    duracao_estimada, dificuldade, palavras_chave):
        """
        Insere um novo módulo no banco de dados
        Retorna o ID do módulo inserido
        """
        self.cursor.execute('''
            INSERT INTO modulos 
            (titulo, descricao, ordem, conteudo_texto, video_url, duracao_estimada, dificuldade, palavras_chave)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (titulo, descricao, ordem, conteudo_texto, video_url, duracao_estimada, dificuldade, palavras_chave))
        
        return self.cursor.lastrowid
    
    def inserir_quiz(self, modulo_id, quiz_data):
        """
        Insere uma pergunta de quiz no banco de dados
        :param modulo_id: ID do módulo relacionado
        :param quiz_data: Dicionário com os dados da pergunta
        """
        self.cursor.execute('''
            INSERT INTO quizzes 
            (modulo_id, pergunta, opcao_a, opcao_b, opcao_c, opcao_d, resposta_correta, explicacao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (modulo_id, quiz_data['pergunta'], quiz_data['opcao_a'], quiz_data['opcao_b'],
            quiz_data['opcao_c'], quiz_data['opcao_d'], quiz_data['resposta'], 
            quiz_data.get('explicacao', '')))
    
    def inserir_simulacao(self, modulo_id, titulo, descricao, tipo, configuracao):
        """
        Insere uma simulação no banco de dados
        :param modulo_id: ID do módulo relacionado
        :param titulo: Título da simulação
        :param descricao: Descrição da simulação
        :param tipo: Tipo de simulação
        :param configuracao: Configuração em formato JSON
        """
        self.cursor.execute('''
            INSERT INTO simulacoes (modulo_id, titulo, descricao, tipo, configuracao)
            VALUES (?, ?, ?, ?, ?)
        ''', (modulo_id, titulo, descricao, tipo, configuracao))
    
    def get_conteudo_introducao(self):
        """
        Retorna o conteúdo HTML do módulo de introdução
        Utiliza a classe ConteudoRedes para obter informações
        """
        return '''
        <div class="conteudo-redes">
            <h2>O que são Redes de Computadores?</h2>
            
            <p>Uma <strong>rede de computadores</strong> é um conjunto de dispositivos eletrônicos interconectados que compartilham recursos e informações. Esses dispositivos podem incluir computadores, servidores, smartphones, impressoras e outros equipamentos.</p>
            
            <div class="destaque" style="background: #e3f2fd; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h3> Objetivos das Redes:</h3>
                <ul>
                    <li><strong>Compartilhamento de recursos:</strong> Impressoras, arquivos, conexão com internet</li>
                    <li><strong>Comunicação:</strong> Email, mensagens, videoconferência</li>
                    <li><strong>Acesso remoto:</strong> Trabalho em qualquer lugar</li>
                    <li><strong>Confiabilidade:</strong> Backup e redundância de dados</li>
                </ul>
            </div>
            
            <h3> Classificação por Extensão Geográfica:</h3>
            
            <table class="tabela-redes" style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                <tr style="background: #667eea; color: white;">
                    <th style="padding: 12px; border: 1px solid #ddd;">Tipo</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Sigla</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Alcance</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Exemplo</th>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Rede Pessoal</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">PAN</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Poucos metros</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Bluetooth</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Rede Local</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">LAN</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Prédio/escritório</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Wi-Fi empresarial</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Rede Metropolitana</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">MAN</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Cidade</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Redes de TV a cabo</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Rede de Longa Distância</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">WAN</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">País/Continente</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Internet</td>
                </tr>
            </table>
            
            <h3> Componentes Básicos de uma Rede:</h3>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin: 20px 0;">
                <div style="background: #f5f5f5; padding: 15px; border-radius: 8px;">
                    <h4> Hardware</h4>
                    <ul>
                        <li>Placa de Rede</li>
                        <li>Switch</li>
                        <li>Roteador</li>
                        <li>Cabos</li>
                    </ul>
                </div>
                
                <div style="background: #f5f5f5; padding: 15px; border-radius: 8px;">
                    <h4> Software</h4>
                    <ul>
                        <li>Sistema Operacional</li>
                        <li>Protocolos</li>
                        <li>Aplicativos</li>
                    </ul>
                </div>
                
                <div style="background: #f5f5f5; padding: 15px; border-radius: 8px;">
                    <h4> Meios de Transmissão</h4>
                    <ul>
                        <li>Cabos de par trançado</li>
                        <li>Fibra óptica</li>
                        <li>Wireless</li>
                    </ul>
                </div>
            </div>
            
            <div class="curiosidade" style="background: #fff3cd; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h4> Curiosidade Histórica:</h4>
                <p>A primeira mensagem enviada na ARPANET (precursora da internet) foi "LO". O sistema travou antes de completar a palavra "LOGIN"!</p>
            </div>
        </div>
        '''
    
    def get_conteudo_modelo_osi(self):
        """Retorna o conteúdo HTML sobre modelo OSI"""
        
        # Constrói o HTML das camadas dinamicamente
        camadas_html = ""
        for camada_num in range(7, 0, -1):
            camada = ConteudoRedes.MODELO_OSI[camada_num]
            cores = ['#ff9999', '#99ff99', '#9999ff', '#ffff99', '#ff99ff', '#99ffff', '#ffb366']
            
            camadas_html += f'''
            <div style="background: {cores[7-camada_num]}; padding: 15px; margin: 5px 0; border-radius: 5px; border-left: 5px solid #667eea;">
                <h4 style="margin: 0;">{camada_num}. {camada['nome']}</h4>
                <p style="margin: 5px 0 0 0;">{camada['descricao']}</p>
                <small>Exemplo: {camada['exemplo']}</small>
            </div>
            '''
        
        return f'''
        <div class="conteudo-redes">
            <h2>Modelo OSI (Open Systems Interconnection)</h2>
            
            <p>O modelo OSI é um padrão internacional que divide a comunicação em redes em 7 camadas, cada uma com funções específicas. Foi desenvolvido pela ISO em 1984 para padronizar os protocolos de comunicação.</p>
            
            <h3> As 7 Camadas do Modelo OSI:</h3>
            
            <div class="camadas-osi" style="margin: 20px 0;">
                {camadas_html}
            </div>
            
            <h3> Processo de Encapsulamento:</h3>
            
            <div style="background: #f0f0f0; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <p>Quando os dados são transmitidos, cada camada adiciona um cabeçalho:</p>
                <pre style="background: #333; color: #fff; padding: 15px; border-radius: 5px;">
    [ Dados ] → Camada de Aplicação
    [ AH | Dados ] → Camada de Apresentação
    [ PH | AH | Dados ] → Camada de Sessão
    [ SH | PH | AH | Dados ] → Camada de Transporte
    [ TH | SH | PH | AH | Dados ] → Camada de Rede
    [ NH | TH | SH | PH | AH | Dados ] → Camada de Enlace
    [ LH | NH | TH | SH | PH | AH | Dados | LT ] → Camada Física
                </pre>
            </div>
            
            <h3> Modelo TCP/IP (Mais Prático)</h3>
            
            <p>O modelo TCP/IP é mais utilizado na prática e possui apenas 4 camadas:</p>
            
            <div style="display: grid; gap: 10px; margin: 20px 0;">
                <div style="background: #4CAF50; color: white; padding: 15px; border-radius: 5px;">
                    <strong>4. Aplicação</strong> (HTTP, FTP, SMTP, DNS)
                </div>
                <div style="background: #2196F3; color: white; padding: 15px; border-radius: 5px;">
                    <strong>3. Transporte</strong> (TCP, UDP)
                </div>
                <div style="background: #FF9800; color: white; padding: 15px; border-radius: 5px;">
                    <strong>2. Internet</strong> (IP, ICMP)
                </div>
                <div style="background: #9C27B0; color: white; padding: 15px; border-radius: 5px;">
                    <strong>1. Acesso à Rede</strong> (Ethernet, Wi-Fi)
                </div>
            </div>
            
            <div class="mnemonico" style="background: #e8f5e8; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h4> Mnemônico para lembrar as camadas (de baixo pra cima):</h4>
                <p style="font-size: 18px;"><strong>F</strong>ísica - <strong>E</strong>nlace - <strong>R</strong>ede - <strong>T</strong>ransporte - <strong>S</strong>essão - <strong>A</strong>presentação - <strong>A</strong>plicação</p>
                <p><em>"FERA TÊM SÁBIA APTIDÃO"</em></p>
            </div>
        </div>
        '''
    
    def get_conteudo_enderecamento_ip(self):
        """Retorna o conteúdo HTML sobre endereçamento IP"""
        
        # Constrói a tabela de classes IP
        classes_html = ""
        for classe, dados in ConteudoRedes.CLASSES_IP.items():
            if classe in ['A', 'B', 'C']:
                classes_html += f'''
                <tr>
                    <td style="padding: 10px; border: 1px solid #ddd;">{classe}</td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{dados['faixa']}</td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{dados['mascara']}</td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{dados['hosts']}</td>
                </tr>
                '''
        
        return f'''
        <div class="conteudo-redes">
            <h2>Endereçamento IP</h2>
            
            <h3> IPv4 (Internet Protocol version 4)</h3>
            
            <p>Endereço de 32 bits representado por 4 números decimais (0-255) separados por pontos.</p>
            
            <div style="background: #e8f4fd; padding: 20px; border-radius: 10px; margin: 20px 0; text-align: center;">
                <p style="font-size: 24px; font-family: monospace;">192 . 168 . 1 . 100</p>
                <p><strong>Formato:</strong> 4 octetos de 8 bits cada</p>
            </div>
            
            <h4>Classes de Endereços IPv4:</h4>
            
            <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                <tr style="background: #667eea; color: white;">
                    <th style="padding: 12px; border: 1px solid #ddd;">Classe</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Faixa</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Máscara</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Hosts</th>
                </tr>
                {classes_html}
            </table>
            
            <h4> Endereços Privados (RFC 1918):</h4>
            
            <ul style="background: #f5f5f5; padding: 20px; border-radius: 10px;">
                <li><strong>Classe A:</strong> 10.0.0.0 - 10.255.255.255</li>
                <li><strong>Classe B:</strong> 172.16.0.0 - 172.31.255.255</li>
                <li><strong>Classe C:</strong> 192.168.0.0 - 192.168.255.255</li>
            </ul>
            
            <h4> Endereços Especiais:</h4>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0;">
                <div style="background: #ffebee; padding: 15px; border-radius: 8px;">
                    <strong>127.0.0.1</strong>
                    <p>Localhost (próprio computador)</p>
                </div>
                <div style="background: #e8f5e8; padding: 15px; border-radius: 8px;">
                    <strong>255.255.255.255</strong>
                    <p>Broadcast limitado</p>
                </div>
                <div style="background: #fff3e0; padding: 15px; border-radius: 8px;">
                    <strong>0.0.0.0</strong>
                    <p>Rota padrão</p>
                </div>
            </div>
            
            <h3> IPv6</h3>
            
            <p>Endereço de 128 bits representado por 8 grupos de 4 dígitos hexadecimais.</p>
            
            <div style="background: #e8f4fd; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <p style="font-size: 18px; font-family: monospace; word-break: break-all;">
                    2001:0db8:85a3:0000:0000:8a2e:0370:7334
                </p>
                <p>Pode ser abreviado: 2001:db8:85a3::8a2e:370:7334</p>
            </div>
            
            <div class="calculadora-ip" style="background: #f3e5f5; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h4> Cálculo de Sub-redes</h4>
                <p>Fórmulas importantes:</p>
                <ul>
                    <li>Número de sub-redes = 2^(número de bits emprestados)</li>
                    <li>Número de hosts por sub-rede = 2^(número de bits de host) - 2</li>
                    <li>O "-2" é porque o primeiro endereço é de rede e o último é de broadcast</li>
                </ul>
                
                <p><strong>Exemplo:</strong> Rede 192.168.1.0/26</p>
                <ul>
                    <li>Máscara: 255.255.255.192</li>
                    <li>Bits emprestados: 2 (26 - 24 = 2)</li>
                    <li>Sub-redes: 2² = 4 sub-redes</li>
                    <li>Hosts por sub-rede: 2⁶ - 2 = 62 hosts</li>
                </ul>
            </div>
        </div>
        '''
    
    def get_conteudo_protocolos(self):
        """Retorna o conteúdo HTML sobre protocolos"""
        
        # Constrói os cards de protocolos
        protocolos_html = ""
        for nome, dados in ConteudoRedes.PROTOCOLOS.items():
            if nome in ['HTTP', 'HTTPS', 'FTP', 'SSH', 'DNS', 'DHCP', 'SMTP', 'POP3']:
                protocolos_html += f'''
                <div style="background: #f5f5f5; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea;">
                    <h4 style="margin: 0 0 10px 0;">{nome}</h4>
                    <p><strong>Porta:</strong> {dados.get('porta', 'N/A')}</p>
                    <p><small>{dados['descricao']}</small></p>
                </div>
                '''
        
        return f'''
        <div class="conteudo-redes">
            <h2>Protocolos de Rede</h2>
            
            <p>Protocolos são conjuntos de regras que definem como os dispositivos se comunicam em rede. Cada protocolo tem uma função específica e opera em determinada camada.</p>
            
            <h3> Principais Protocolos e suas Portas:</h3>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin: 20px 0;">
                {protocolos_html}
            </div>
            
            <h3> Como funciona o DNS?</h3>
            
            <div style="background: #fff3e0; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <ol style="margin: 0;">
                    <li>Você digita "google.com" no navegador</li>
                    <li>Seu computador consulta o servidor DNS configurado</li>
                    <li>O servidor DNS consulta outros servidores se necessário</li>
                    <li>O DNS retorna o IP: 142.250.218.78</li>
                    <li>Seu navegador se conecta a esse IP</li>
                </ol>
            </div>
            
            <h3> DHCP - Atribuição Automática de IP</h3>
            
            <div style="background: #e8f5e8; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <p><strong>Processo DORA:</strong></p>
                <ul>
                    <li><strong>D</strong>iscover - Cliente procura servidor DHCP</li>
                    <li><strong>O</strong>ffer - Servidor oferece um IP</li>
                    <li><strong>R</strong>equest - Cliente solicita o IP oferecido</li>
                    <li><strong>A</strong>cknowledge - Servidor confirma</li>
                </ul>
            </div>
            
            <h3> Comparação TCP x UDP</h3>
            
            <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                <tr style="background: #667eea; color: white;">
                    <th style="padding: 12px; border: 1px solid #ddd;">Característica</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">TCP</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">UDP</th>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Conexão</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Orientado à conexão</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Não orientado</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Confiabilidade</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Alta (confirma entrega)</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Baixa (não confirma)</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Velocidade</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Mais lento</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Mais rápido</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Uso</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Web, Email, FTP</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Streaming, VoIP, Games</td>
                </tr>
            </table>
        </div>
        '''
    
    def get_conteudo_topologias(self):
        """Retorna o conteúdo HTML sobre topologias"""
        
        # Constrói os cards de topologias
        topologias_html = ""
        for nome, dados in ConteudoRedes.TOPOLOGIAS.items():
            topologias_html += f'''
            <div style="background: #f5f5f5; padding: 20px; border-radius: 10px; margin: 15px 0;">
                <h3 style="color: #667eea;">{nome}</h3>
                <p>{dados['descricao']}</p>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 15px;">
                    <div style="background: #e8f5e8; padding: 10px; border-radius: 5px;">
                        <strong> Vantagens:</strong>
                        <ul style="margin: 10px 0 0 20px;">
                            {''.join([f'<li>{v}</li>' for v in dados['vantagens']])}
                        </ul>
                    </div>
                    
                    <div style="background: #ffebee; padding: 10px; border-radius: 5px;">
                        <strong> Desvantagens:</strong>
                        <ul style="margin: 10px 0 0 20px;">
                            {''.join([f'<li>{v}</li>' for v in dados['desvantagens']])}
                        </ul>
                    </div>
                </div>
                
                <p style="margin-top: 15px;"><strong>Uso comum:</strong> {dados['uso']}</p>
            </div>
            '''
        
        return f'''
        <div class="conteudo-redes">
            <h2>Topologias de Rede</h2>
            
            <p>Topologia é a forma como os dispositivos estão organizados e conectados em uma rede. A escolha da topologia afeta custo, desempenho e confiabilidade.</p>
            
            {topologias_html}
            
            <h3> Comparação das Topologias:</h3>
            
            <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                <tr style="background: #667eea; color: white;">
                    <th style="padding: 12px; border: 1px solid #ddd;">Característica</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Estrela</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Barramento</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Anel</th>
                    <th style="padding: 12px; border: 1px solid #ddd;">Malha</th>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Custo</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Médio</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Baixo</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Médio</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Alto</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Confiabilidade</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Média</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Baixa</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Média</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Alta</td>
                </tr>
                <tr>
                    <td style="padding: 12px; border: 1px solid #ddd;">Manutenção</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Fácil</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Difícil</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Média</td>
                    <td style="padding: 12px; border: 1px solid #ddd;">Complexa</td>
                </tr>
            </table>
        </div>
        '''
    
    # ============================================
    # MÉTODOS CRUD PARA USUÁRIOS
    # ============================================
    
    def criar_usuario(self, nome, email, senha):
        """
        Cria um novo usuário no sistema
        :param nome: Nome do usuário
        :param email: Email do usuário
        :param senha: Senha do usuário
        :return: ID do usuário criado ou None se email já existe
        """
        try:
            self.cursor.execute('''
                INSERT INTO usuarios (nome, email, senha, data_cadastro)
                VALUES (?, ?, ?, ?)
            ''', (nome, email, senha, datetime.now()))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            return None  # Email já cadastrado
    
    def verificar_login(self, email, senha):
        """
        Verifica as credenciais do usuário
        :param email: Email do usuário
        :param senha: Senha do usuário
        :return: Dados do usuário ou None
        """
        self.cursor.execute('''
            SELECT id, nome, email, progresso_total, pontuacao_geral 
            FROM usuarios WHERE email = ? AND senha = ?
        ''', (email, senha))
        
        usuario = self.cursor.fetchone()
        
        # Atualiza último acesso
        if usuario:
            self.cursor.execute('''
                UPDATE usuarios SET ultimo_acesso = ? WHERE id = ?
            ''', (datetime.now(), usuario['id']))
            self.conn.commit()
        
        return usuario
    
    # ============================================
    # MÉTODOS PARA MÓDULOS
    # ============================================
    
    def get_modulos(self):
        """Retorna todos os módulos ordenados por ordem"""
        self.cursor.execute('SELECT * FROM modulos ORDER BY ordem')
        return self.cursor.fetchall()

    def get_usuario(self, usuario_id):
        """Retorna os dados principais de um usuário."""
        self.cursor.execute('''
            SELECT id, nome, email, data_cadastro, progresso_total, pontuacao_geral
            FROM usuarios
            WHERE id = ?
        ''', (usuario_id,))
        usuario = self.cursor.fetchone()
        return dict(usuario) if usuario else None
    
    def get_modulo(self, modulo_id):
        """Retorna um módulo específico pelo ID"""
        self.cursor.execute('SELECT * FROM modulos WHERE id = ?', (modulo_id,))
        return self.cursor.fetchone()
    
    def get_quizzes(self, modulo_id):
        """Retorna os quizzes de um módulo"""
        self.cursor.execute('SELECT * FROM quizzes WHERE modulo_id = ? ORDER BY id', (modulo_id,))
        return self.cursor.fetchall()
    
    def get_simulacao(self, modulo_id):
        """Retorna a simulação de um módulo"""
        self.cursor.execute('SELECT * FROM simulacoes WHERE modulo_id = ? ORDER BY id LIMIT 1', (modulo_id,))
        return self.cursor.fetchone()

    def get_simulacao_por_id(self, simulacao_id, modulo_id):
        """Retorna uma simulação específica."""
        self.cursor.execute('''
            SELECT * FROM simulacoes WHERE id = ? AND modulo_id = ?
        ''', (simulacao_id, modulo_id))
        return self.cursor.fetchone()
    
    # ============================================
    # MÉTODOS PARA PROGRESSO DO ALUNO
    # ============================================
    
    def salvar_progresso_quiz(self, usuario_id, modulo_id, pontuacao):
        """
        Salva o progresso do aluno em um quiz
        :param usuario_id: ID do usuário
        :param modulo_id: ID do módulo
        :param pontuacao: Pontuação obtida
        """
        # Verifica se já existe registro
        self.cursor.execute('''
            SELECT id FROM progresso_aluno 
            WHERE usuario_id = ? AND modulo_id = ?
        ''', (usuario_id, modulo_id))
        
        existe = self.cursor.fetchone()
        
        quiz_concluido = 1 if pontuacao >= 70 else 0

        if existe:
            atual = self.cursor.execute('''
                SELECT pontuacao_quiz, quiz_concluido
                FROM progresso_aluno
                WHERE usuario_id = ? AND modulo_id = ?
            ''', (usuario_id, modulo_id)).fetchone()

            melhor_pontuacao = max(atual['pontuacao_quiz'], pontuacao)
            concluido = 1 if atual['quiz_concluido'] or quiz_concluido else 0

            self.cursor.execute('''
                UPDATE progresso_aluno 
                SET quiz_concluido = ?,
                    pontuacao_quiz = ?,
                    tentativas_quiz = tentativas_quiz + 1,
                    data_conclusao = CASE
                        WHEN ? = 1 THEN CURRENT_TIMESTAMP
                        ELSE data_conclusao
                    END
                WHERE usuario_id = ? AND modulo_id = ?
            ''', (concluido, melhor_pontuacao, concluido, usuario_id, modulo_id))
        else:
            # Cria novo registro
            self.cursor.execute('''
                INSERT INTO progresso_aluno 
                (usuario_id, modulo_id, quiz_concluido, pontuacao_quiz, tentativas_quiz, data_inicio, data_conclusao)
                VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP, ?)
            ''', (
                usuario_id,
                modulo_id,
                quiz_concluido,
                pontuacao,
                datetime.now() if quiz_concluido else None,
            ))
        
        self.conn.commit()
        self.atualizar_progresso_total(usuario_id)
    
    def salvar_progresso_simulacao(self, usuario_id, modulo_id):
        """
        Salva o progresso do aluno em uma simulação
        :param usuario_id: ID do usuário
        :param modulo_id: ID do módulo
        """
        self.cursor.execute('''
            UPDATE progresso_aluno 
            SET simulacao_concluida = 1
            WHERE usuario_id = ? AND modulo_id = ?
        ''', (usuario_id, modulo_id))
        
        if self.cursor.rowcount == 0:
            self.cursor.execute('''
                INSERT INTO progresso_aluno 
                (usuario_id, modulo_id, simulacao_concluida, data_inicio)
                VALUES (?, ?, 1, CURRENT_TIMESTAMP)
            ''', (usuario_id, modulo_id))
        
        self.conn.commit()
        self.atualizar_progresso_total(usuario_id)
    
    def get_progresso_usuario(self, usuario_id):
        """
        Retorna o progresso do usuário em todos os módulos
        :param usuario_id: ID do usuário
        :return: Lista com progresso por módulo
        """
        self.cursor.execute('''
            SELECT m.*,
                COALESCE(p.quiz_concluido, 0) as quiz_concluido,
                COALESCE(p.simulacao_concluida, 0) as simulacao_concluida,
                COALESCE(p.pontuacao_quiz, 0) as pontuacao_quiz,
                COALESCE(p.tentativas_quiz, 0) as tentativas_quiz
            FROM modulos m
            LEFT JOIN progresso_aluno p ON m.id = p.modulo_id AND p.usuario_id = ?
            ORDER BY m.ordem
        ''', (usuario_id,))
        return self.cursor.fetchall()
    
    def atualizar_progresso_total(self, usuario_id):
        """
        Calcula e atualiza o progresso total do usuário
        :param usuario_id: ID do usuário
        """
        # Total de módulos
        self.cursor.execute('SELECT COUNT(*) FROM modulos')
        total_modulos = self.cursor.fetchone()[0]
        
        # Módulos completamente concluídos (quiz e simulação)
        self.cursor.execute('''
            SELECT COUNT(*) FROM progresso_aluno 
            WHERE usuario_id = ? AND quiz_concluido = 1 AND simulacao_concluida = 1
        ''', (usuario_id,))
        modulos_concluidos = self.cursor.fetchone()[0]
        
        # Calcula porcentagem
        progresso = int((modulos_concluidos / total_modulos) * 100) if total_modulos > 0 else 0
        
        # Atualiza na tabela de usuários
        self.cursor.execute('''
            UPDATE usuarios SET progresso_total = ? WHERE id = ?
        ''', (progresso, usuario_id))
        
        # Calcula média das pontuações
        self.cursor.execute('''
            SELECT AVG(pontuacao_quiz) FROM progresso_aluno 
            WHERE usuario_id = ? AND pontuacao_quiz > 0
        ''', (usuario_id,))
        media = self.cursor.fetchone()[0]
        
        if media:
            self.cursor.execute('''
                UPDATE usuarios SET pontuacao_geral = ? WHERE id = ?
            ''', (int(media), usuario_id))
        
        self.conn.commit()
    
    def get_estatisticas_usuario(self, usuario_id):
        """
        Retorna estatísticas detalhadas do usuário
        :param usuario_id: ID do usuário
        :return: Dicionário com estatísticas
        """
        stats = {}
        
        # Total de módulos
        self.cursor.execute('SELECT COUNT(*) FROM modulos')
        stats['total_modulos'] = self.cursor.fetchone()[0]
        
        # Módulos concluídos
        self.cursor.execute('''
            SELECT COUNT(*) FROM progresso_aluno 
            WHERE usuario_id = ? AND quiz_concluido = 1 AND simulacao_concluida = 1
        ''', (usuario_id,))
        stats['modulos_concluidos'] = self.cursor.fetchone()[0]
        
        # Média de pontuação
        self.cursor.execute('''
            SELECT AVG(pontuacao_quiz) FROM progresso_aluno 
            WHERE usuario_id = ? AND pontuacao_quiz > 0
        ''', (usuario_id,))
        stats['media_pontuacao'] = self.cursor.fetchone()[0] or 0
        
        # Total de tentativas
        self.cursor.execute('''
            SELECT SUM(tentativas_quiz) FROM progresso_aluno WHERE usuario_id = ?
        ''', (usuario_id,))
        stats['total_tentativas'] = self.cursor.fetchone()[0] or 0
        
        return stats

    def get_estatisticas_perfil(self, usuario_id):
        """Retorna estatísticas prontas para a tela de perfil."""
        total_modulos = self.contar_modulos()
        self.cursor.execute('''
            SELECT
                SUM(CASE WHEN quiz_concluido = 1 THEN 1 ELSE 0 END) AS modulos_quiz_concluidos,
                SUM(CASE WHEN simulacao_concluida = 1 THEN 1 ELSE 0 END) AS modulos_simulacao_concluidos,
                AVG(CASE WHEN pontuacao_quiz > 0 THEN pontuacao_quiz END) AS media_pontuacao,
                MAX(pontuacao_quiz) AS melhor_pontuacao,
                SUM(tentativas_quiz) AS total_tentativas
            FROM progresso_aluno
            WHERE usuario_id = ?
        ''', (usuario_id,))
        stats = self.cursor.fetchone()
        return {
            'total_modulos': total_modulos,
            'modulos_quiz_concluidos': stats['modulos_quiz_concluidos'] or 0,
            'modulos_simulacao_concluidos': stats['modulos_simulacao_concluidos'] or 0,
            'media_pontuacao': int(stats['media_pontuacao'] or 0),
            'melhor_pontuacao': stats['melhor_pontuacao'] or 0,
            'total_tentativas': stats['total_tentativas'] or 0,
        }

    def get_historico_quizzes(self, usuario_id):
        """Retorna o histórico de quizzes do usuário."""
        self.cursor.execute('''
            SELECT
                m.titulo AS modulo_titulo,
                p.pontuacao_quiz,
                p.tentativas_quiz,
                p.data_conclusao
            FROM progresso_aluno p
            JOIN modulos m ON m.id = p.modulo_id
            WHERE p.usuario_id = ? AND p.pontuacao_quiz > 0
            ORDER BY COALESCE(p.data_conclusao, p.data_inicio) DESC
        ''', (usuario_id,))
        return [dict(item) for item in self.cursor.fetchall()]

    def get_resumo_certificado(self, usuario_id):
        """Retorna os dados mínimos para emissão do certificado."""
        self.cursor.execute('''
            SELECT
                u.nome,
                u.data_cadastro,
                COUNT(m.id) AS total_modulos,
                SUM(CASE WHEN p.quiz_concluido = 1 AND p.simulacao_concluida = 1 THEN 1 ELSE 0 END) AS concluidos
            FROM usuarios u
            CROSS JOIN modulos m
            LEFT JOIN progresso_aluno p
                ON p.modulo_id = m.id AND p.usuario_id = u.id
            WHERE u.id = ?
        ''', (usuario_id,))
        resumo = self.cursor.fetchone()
        return {
            'nome': resumo['nome'],
            'data_cadastro': resumo['data_cadastro'],
            'total_modulos': resumo['total_modulos'] or 0,
            'concluidos': resumo['concluidos'] or 0,
        }
    
    # ============================================
    # MÉTODOS PARA ANOTAÇÕES
    # ============================================
    
    def adicionar_anotacao(self, usuario_id, modulo_id, texto):
        """
        Adiciona uma anotação do aluno
        :param usuario_id: ID do usuário
        :param modulo_id: ID do módulo
        :param texto: Texto da anotação
        """
        self.cursor.execute('''
            INSERT INTO anotacoes (usuario_id, modulo_id, texto)
            VALUES (?, ?, ?)
        ''', (usuario_id, modulo_id, texto.strip()))
        self.conn.commit()
    
    def get_anotacoes(self, usuario_id, modulo_id=None):
        """
        Retorna as anotações do aluno
        :param usuario_id: ID do usuário
        :param modulo_id: ID do módulo (opcional)
        :return: Lista de anotações
        """
        if modulo_id:
            self.cursor.execute('''
                SELECT * FROM anotacoes 
                WHERE usuario_id = ? AND modulo_id = ?
                ORDER BY data_criacao DESC
            ''', (usuario_id, modulo_id))
        else:
            self.cursor.execute('''
                SELECT a.*, m.titulo as modulo_titulo
                FROM anotacoes a
                JOIN modulos m ON a.modulo_id = m.id
                WHERE a.usuario_id = ?
                ORDER BY a.data_criacao DESC
            ''', (usuario_id,))
        return self.cursor.fetchall()

    def contar_modulos(self):
        self.cursor.execute('SELECT COUNT(*) FROM modulos')
        return self.cursor.fetchone()[0]
    
    def fechar_conexao(self):
        """Fecha a conexão com o banco de dados"""
        self.conn.close()
