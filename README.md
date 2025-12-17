# FastAPI Task Management API

## 📖 Sobre o Projeto
Este é um projeto de nível pleno, desenvolvido para aprendizado e prática de:
- Controle e manipulação de dados.
- Testes de CI/CD.
- Autenticação de nível 2.

O objetivo é proporcionar um método ágil de aprendizado, utilizando inteligência artificial para otimizar o desenvolvimento e a compreensão de conceitos fundamentais.

---

## 🚀 Funcionalidades
- **Gerenciamento de Tarefas**:
  - Criar, ler, atualizar e deletar tarefas.
  - Persistência de dados utilizando SQLite.
- **Autenticação Segura**:
  - Login com geração de tokens JWT.
  - Proteção de rotas com autenticação baseada em tokens.
- **Gerenciamento de Usuários**:
  - Criação de usuários com validação de senhas fortes.
- **Prática de CI/CD**:
  - Estrutura preparada para integração contínua e entrega contínua.

---

## 🛠️ Tecnologias Utilizadas
- **Linguagem**: Python
- **Framework**: FastAPI
- **Banco de Dados**: SQLite
- **Autenticação**: OAuth2 com JWT

---

## 🎯 Objetivo
Este projeto foi desenvolvido para:
- Praticar conceitos de desenvolvimento backend.
- Aprender e aplicar autenticação segura.
- Trabalhar com persistência de dados em um banco de dados relacional.
- Explorar métodos ágeis de aprendizado e desenvolvimento utilizando IA.

---

## 📝 Como Executar
1. Clone o repositório:
   ```bash
   git clone <URL_DO_REPOSITORIO>
   ```
2. Navegue até o diretório do projeto:
   ```bash
   cd teste-1/backend
   ```
3. Crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
5. Execute o servidor:
   ```bash
   uvicorn main:app --reload
   ```
6. Acesse a documentação interativa da API em:
   - [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 📂 Estrutura do Projeto
- **`main.py`**: Contém toda a lógica da API, incluindo rotas, autenticação e integração com o banco de dados.
- **Banco de Dados**: SQLite é utilizado para persistência de dados.

---

## 🤝 Contribuição
Este projeto é voltado para aprendizado, mas contribuições são bem-vindas. Sinta-se à vontade para abrir issues ou enviar pull requests.

---

## ⏳ Prazo e Carga Horária
- **Prazo**: 3 dias.
- **Dedicação Diária**: 3 horas de estudo e prática.
- **Início**: 16 de dezembro de 2025, às 21:00.

---

## 🔮 Futuro do Projeto
- **Estrutura Robusta e Escalável**:
  - Suporte a múltiplos acessos simultâneos.
  - Gerenciamento de dados escalável.
- **Desenvolvimento de Frontend**:
  - Criação de uma interface para aprendizado e prática de desenvolvimento frontend.
- **Testes de Qualidade e Segurança**:
  - Realização de testes de QA (Quality Assurance).
  - Testes de penetração para garantir a segurança da aplicação.

---

> **Nota**: Este projeto é apenas para fins educacionais e não deve ser usado em produção sem as devidas adaptações e melhorias.