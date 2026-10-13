from sqlalchemy import text

from connection import engine


try:
    with engine.connect() as connection:
        resultado = connection.execute(text("SELECT 1"))
        print("Conexão com o MySQL realizada com sucesso!")
        print("Resultado:", resultado.scalar())

except Exception as erro:
    print("Erro ao conectar com o MySQL:")
    print(erro)