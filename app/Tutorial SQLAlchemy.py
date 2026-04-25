from sqlalchemy import create_engine
from sqlalchemy import text
from sqlalchemy.orm import Session


#Engine
#L'engine permet de maintenir la connexion avec la base de données
engine = create_engine("sqlite+pysqlite:///:memory:", echo=True)
#sqlite : indique la class de l'objet à considérer
#pysqlite : indique quelle DBAPI "Python Database API Specification" utiliser (ensemble de méthodes)
#puis chemin vers la db
#A noter qu'il faut effectuer une requête pour que la connexion soit effectivement établie

#Transactions
#Engine provides a connection object (allowing interactions withg the db)
#The with statement is the Python context manager to limit the use of the resource created by the connection
with engine.connect() as conn:
    result = conn.execute(text("select 'Hello world'"))
    print(result.all())

#A transaction is always active. The transaction is ended by a rollback.
#So the transaction is not committed automatically. To commit, we use connection.commit
with engine.connect() as conn:
    conn.execute(text("CREATE TABLE some_table (x int, y int)"))
    conn.execute(
        text("INSERT INTO some_table (x, y) VALUES (:x, :y)"),
        [{"x": 1, "y": 1}, {"x": 2, "y": 4}],
    )
    conn.commit()

#We can use the engine.begin() statement to make the engine a transaction ending by a commit or a rollback if an exception is raised
#We prefer the begin format as it is simpler
with engine.begin() as conn:
    conn.execute(
        text("INSERT INTO some_table (x, y) VALUES (:x, :y)"),
        [{"x": 6, "y": 8}, {"x": 9, "y": 10}],
    )

#Statements execution
#Fetching rows
with engine.connect() as conn:
    result = conn.execute(text("SELECT x, y FROM some_table")) #We SELECT all rows of the table as a result
    #There are many methods associated with result (as result.all() to get all the rows)
    #The rows are named tuples
    for row in result:
        print(f"x: {row.x} y:{row.y}")
    #tuple assignment
    for x, y in result:
        pass
    #Integer index
    for row in result:
        x = row[0]
    #Attribute name
    for tow in result:
        y = row.y
        print(f"Row: {row.x}, {y}")
    #Mapping access (dictionary like)
    for dict_row in result.mappings():
        x = dict_row["x"]
        y = dict_row["y"]

#Sending parameters
#We might want to add parameters to our SQL statements (to specify which row to select for example)
with engine.connect() as conn:
    result = conn.execute(text("SELECT x, y FROM some_table WHERE y > :y"), {"y": 2})
    for row in result:
        print(f"x: {row.x} y: {row.y}")

#Session
#We use session to allow SQLAlchemy to manage multiple objects itself
#More precisely, it manages identity maps, INSERT/UPDATE/DELETE, rollbacks etc.
stmt = text("SELECT x, y FROM some_table WHERE y > :y ORDER BY x, y")
with Session(engine) as session:
    result = session.execute(stmt, {'y': 6})
    for row in result:
        print(f'x: {row.x}, y: {row.y}')
#The ORM layer we have added manage the mapping and relations (SQL code)
#Session has the feature "commit as you go"
with Session(engine) as session:
    result = session.execute(
        text("UPDATE some_table SET y=:y WHERE x=:x"),
        [{"x": 9, "y": 11}, {"x": 13, "y": 15}],
    )
    session.commit()


#Metadata
from sqlalchemy import MetaData
metadata_obj = MetaData()
#We often use only one MetaData object by application
from sqlalchemy import Table, Column, Integer, String
user_table = Table(
    "user_account", #When we wish to write code refering to user_account table in the db, we will use the variable user_account
    metadata_obj, #Assign to MetaData collection
    Column("id", Integer, primary_key=True), #Col in a db table and assigns itself to a Table object
    Column("name", String(30)),
    Column("fullname", String),
)

#We can access components of a Col and Table such as:
user_table.c.name
# => Column('name', String(length=30), table=<user_account>)
user_table.c.keys()
# => ['id', 'name', 'fullname']
#See more: https://docs.sqlalchemy.org/en/20/core/metadata.html



