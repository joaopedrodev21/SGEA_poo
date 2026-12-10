import sqlite3
from pathlib import Path

# Caminho padrão do arquivo de banco de dados SQLite na raiz do projeto
DB_PATH = Path(__file__).resolve().parent.parent / "sgea.db"


def obter_conexao(caminho_db: Path = DB_PATH) -> sqlite3.Connection:
    """Abre uma conexão SQLite com chaves estrangeiras ativas e colunas acessíveis pelo nome."""
    conn = sqlite3.connect(caminho_db)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas pelo nome: linha["titulo"]
    conn.execute("PRAGMA foreign_keys = ON;")  # Ativa integridade referencial
    return conn


def inicializar_banco(caminho_db: Path = DB_PATH) -> None:
    """Cria as tabelas do sistema se ainda não existirem."""
    with obter_conexao(caminho_db) as conn:
        conn.executescript("""
        -- 1. Tabela Evento
        CREATE TABLE IF NOT EXISTS eventos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            edicao TEXT NOT NULL UNIQUE,
            data_inicio TEXT NOT NULL,
            data_fim TEXT NOT NULL,
            prazo_submissao TEXT NOT NULL
        );

        -- 2. Tabela Participante
        CREATE TABLE IF NOT EXISTS participantes (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            cpf TEXT NOT NULL UNIQUE,
            senha_hash TEXT
        );

        -- 3. Tabela Papel (Herança com Discriminador)
        CREATE TABLE IF NOT EXISTS papeis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participante_id INTEGER NOT NULL,
            tipo_papel TEXT NOT NULL, -- 'Ouvinte', 'Avaliador', 'Autor'
            instituicao TEXT,         -- Exclusivo Ouvinte
            possui_notebook INTEGER,  -- Exclusivo Ouvinte (0 ou 1)
            area_especialidade TEXT,  -- Exclusivo Avaliador
            titulacao TEXT,           -- Exclusivo Avaliador
            orcid TEXT,               -- Exclusivo Autor
            FOREIGN KEY (participante_id) REFERENCES participantes(id) ON DELETE CASCADE,
            UNIQUE(participante_id, tipo_papel) -- Restrição UML: 1 papel por tipo por participante
        );

        -- 4. Tabela Atividade (Herança de Palestra, Oficina, Minicurso)
        CREATE TABLE IF NOT EXISTS atividades (
            codigo INTEGER PRIMARY KEY,
            evento_id INTEGER NOT NULL,
            titulo TEXT NOT NULL,
            data_hora TEXT NOT NULL,
            carga_horaria INTEGER NOT NULL,
            vagas_totais INTEGER NOT NULL,
            tipo_atividade TEXT NOT NULL, -- 'Palestra', 'Oficina', 'Minicurso'
            palestrante TEXT,             -- Exclusivo Palestra
            auditorio TEXT,               -- Exclusivo Palestra
            facilitador TEXT,             -- Exclusivo Oficina
            material_necessario TEXT,     -- Exclusivo Oficina
            instrutor TEXT,               -- Exclusivo Minicurso
            laboratorio TEXT,             -- Exclusivo Minicurso
            exige_notebook INTEGER,       -- Exclusivo Minicurso (0 ou 1)
            FOREIGN KEY (evento_id) REFERENCES eventos(id) ON DELETE CASCADE
        );

        -- 5. Tabela Inscricao
        CREATE TABLE IF NOT EXISTS inscricoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ouvinte_participante_id INTEGER NOT NULL,
            atividade_codigo INTEGER NOT NULL,
            data_inscricao TEXT NOT NULL,
            presente INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (ouvinte_participante_id) REFERENCES participantes(id) ON DELETE CASCADE,
            FOREIGN KEY (atividade_codigo) REFERENCES atividades(codigo) ON DELETE CASCADE,
            UNIQUE(ouvinte_participante_id, atividade_codigo) -- Restrição UML: máx 1 inscrição por ouvinte
        );

        -- 6. Tabela Trabalho Acadêmico
        CREATE TABLE IF NOT EXISTS trabalhos_academicos (
            id INTEGER PRIMARY KEY,
            evento_id INTEGER NOT NULL,
            titulo TEXT NOT NULL,
            resumo TEXT NOT NULL,
            area_tematica TEXT NOT NULL,
            status TEXT NOT NULL,
            nota_final REAL,
            parecer TEXT NOT NULL DEFAULT '',
            avaliador_participante_id INTEGER,
            FOREIGN KEY (evento_id) REFERENCES eventos(id) ON DELETE CASCADE,
            FOREIGN KEY (avaliador_participante_id) REFERENCES participantes(id)
        );

        -- 7. Tabela Trabalho_Autor (Associação N:M entre Trabalho e Autores)
        CREATE TABLE IF NOT EXISTS trabalho_autores (
            trabalho_id INTEGER NOT NULL,
            autor_participante_id INTEGER NOT NULL,
            PRIMARY KEY (trabalho_id, autor_participante_id),
            FOREIGN KEY (trabalho_id) REFERENCES trabalhos_academicos(id) ON DELETE CASCADE,
            FOREIGN KEY (autor_participante_id) REFERENCES participantes(id) ON DELETE CASCADE
        );

        -- 8. Tabela Certificado
        CREATE TABLE IF NOT EXISTS certificados (
            codigo_validacao TEXT PRIMARY KEY,
            participante_id INTEGER NOT NULL,
            data_emissao TEXT NOT NULL,
            tipo_certificado TEXT NOT NULL, -- 'Participacao', 'Trabalho', 'Avaliacao'
            carga_horaria INTEGER,
            titulo_trabalho TEXT,
            titulo_trabalho_avaliado TEXT,
            FOREIGN KEY (participante_id) REFERENCES participantes(id) ON DELETE CASCADE
        );
        """)
        colunas = {linha["name"] for linha in conn.execute("PRAGMA table_info(participantes)")}
        if "senha_hash" not in colunas:
            conn.execute("ALTER TABLE participantes ADD COLUMN senha_hash TEXT")
