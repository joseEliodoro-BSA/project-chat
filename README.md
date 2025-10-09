# project-chat

# Migrations
1. com a dependência do `alembic` instalada, gere o diretório de `migrations/` com o comando.
```bash
alembic init migrations
```

2. No arquivo `alembic.ini`, ajuste a URL do banco:
```bash
sqlalchemy.url = sqlite:///meubanco.db
```

3. No arquivo `migrations/env.py`, importe sua Base (normalmente de models.py) e adicione:
```bash
from database import Base
from models import Entity # importe todas as entidades do projeto
target_metadata = Base.metadata
```

4. Para criar sua migração utilize o comando abaixo.
```bash
alembic revision --autogenerate -m "Cria tabelas iniciais"
```

5. O comando abaixo aplica a migração no banco de dados.
```bash
alembic upgrade head
```