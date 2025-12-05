import mysql.connector

# login do banco de dados
mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="root",
  database="semeia_coding"
)

mycursor = mydb.cursor()

# cadastro no banco de dados
def cadastro_bd(nome, email, senha, papel_usuario):
    val = (nome,email,senha,papel_usuario)
    sql = "INSERT INTO usuario (nome, email_login, senha_hash, papel_usuario) VALUES (%s, %s, %s, %s)"
    mycursor.execute(sql, val)
    mydb.commit()

# login (consulta o banco)
def login_db(email, senha):
  val = (email, senha)
  sql = "SELECT * FROM usuario WHERE email_login = %s AND senha_hash = %s;"
  mycursor.execute(sql, val)
  myresult = mycursor.fetchall()
  
  print(myresult) # retorna uma tupla dentro de uma lista
  if myresult != []:
    id_db = myresult[0][0]
    email_db = myresult[0][2]
    senha_db = myresult[0][3]
    if email == email_db and senha == senha:
      return id_db # retorna a id do usuario
  else:
    return False # retorna falso
  # o valor retornado será utilizado no backend principal (e front)

def get_user_id(email):
  val = [email]
  sql = "SELECT * FROM usuario WHERE email_login = %s;"
  mycursor.execute(sql, val)
  myresult = mycursor.fetchall()
  return myresult[0][0]

# tela de acompanhamento
def acompanhamento_db(email):
  id = get_user_id(email)
  val = [id]
  sql = "SELECT * FROM ordem_expedicao WHERE id_gestor_resp = %s;"
  mycursor.execute(sql, val)
  myresult = mycursor.fetchall()
  return myresult

def add_municipio(nome, uf):
  val = (nome,uf)
  sql = "INSERT INTO municipio (nome, uf) VALUES (%s, %s)"
  mycursor.execute(sql, val)
  mydb.commit()

def municipio_check(nome, uf):
  val = (nome,uf)
  sql = "SELECT * FROM municipio WHERE nome = %s AND uf = %s;"
  mycursor.execute(sql, val)
  myresult = mycursor.fetchall()
  print(myresult)
  return myresult

def novo_pedido(municipio, uf, email):
  id_user = get_user_id(email)
  municipio_cadastrado = municipio_check(municipio,uf)
  
  if municipio_cadastrado == []:
    add_municipio(municipio, uf)
    municipio_cadastrado = municipio_check(municipio,uf)

  val = (municipio_cadastrado[0][0],"2025-12-04",1,id_user)
  sql = "INSERT INTO ordem_expedicao (id_municipio, data_prevista, status, id_gestor_resp) VALUES (%s, %s, %s, %s)"
  mycursor.execute(sql, val)
  mydb.commit()

def atualizar_status_pedido(id):
  val = [id]
  sql = "SELECT * FROM ordem_expedicao WHERE id_expedicao = %s;"
  mycursor.execute(sql, val)
  myresult = mycursor.fetchall()
  
  print(myresult)

  status_atual = myresult[0][3]

  # Mapear status para ordem numérica
  status_map = {
      'PLANEJADA': 1,
      'EXPEDIDA': 2,
      'CONCLUIDA': 3,
      'CANCELADA': 4
  }
  
  # Mapear números de volta para status
  reverse_status_map = {
      1: 'PLANEJADA',
      2: 'EXPEDIDA',
      3: 'CONCLUIDA',
      4: 'CANCELADA'
  }
  
  # Obter o número do status atual
  status_num = status_map.get(status_atual)
  
  if status_num is None:
      print(f"Status desconhecido: {status_atual}")
      return False
  
  # Verificar se pode avançar
  if status_num >= 4:
      print(f"Status máximo alcançado para pedido {id_pedido}")
      return False
  
  # Próximo status
  proximo_status_num = status_num + 1
  proximo_status = reverse_status_map.get(proximo_status_num)

  val2 = (proximo_status,id)
  sql2 = "UPDATE ordem_expedicao SET status = %s WHERE id_expedicao = %s;"
  mycursor.execute(sql2, val2)
  mydb.commit()

def deletar_pedido_db(id_pedido):
  try:
      print(f"Tentando deletar pedido ID: {id_pedido}")
      
      # Primeiro, verificar se o pedido existe
      val = (id_pedido,)
      sql_check = "SELECT * FROM ordem_expedicao WHERE id_expedicao = %s"
      mycursor.execute(sql_check, val)
      pedido = mycursor.fetchall()
      
      if not pedido:
          print(f"Pedido com ID {id_pedido} não encontrado")
          return False
      
      print(f"Pedido encontrado: {pedido[0]}")
      
      # Verificar se há movimentações de estoque relacionadas
      sql_check_mov = "SELECT COUNT(*) FROM movimento_estoque WHERE id_ordem_expedicao = %s"
      mycursor.execute(sql_check_mov, val)
      count_mov = mycursor.fetchone()[0]
      
      if count_mov > 0:
          print(f"Pedido {id_pedido} possui {count_mov} movimentações de estoque relacionadas.")
          sql_delete_mov = "DELETE FROM movimento_estoque WHERE id_ordem_expedicao = %s"
          mycursor.execute(sql_delete_mov, val)
          print(f"{count_mov} movimentações de estoque deletadas")
      
      # Deletar o pedido
      sql_delete = "DELETE FROM ordem_expedicao WHERE id_expedicao = %s"
      mycursor.execute(sql_delete, val)
      mydb.commit()
      
      print(f"Pedido {id_pedido} deletado com sucesso")
      return True
      
  except Exception as e:
      print(f"Erro ao deletar pedido {id_pedido}: {str(e)}")
      mydb.rollback()  # Reverter em caso de erro
      return False