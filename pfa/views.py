from django.shortcuts import render
from django.db import connection

def index(request):
    return render(request, 'index.html')


from django.contrib.auth import logout
from django.shortcuts import redirect

def test(request):
    logout(request)
    # Redirection vers la page d'accueil ou une autre page
    return redirect('/admin/')


def commandes(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT *  FROM restaurant_commande ")
        resultat = cursor.fetchall()
        data = []
        for row in resultat:
           columns = [col[0] for col in cursor.description]
           row_data = dict(zip(columns, row))
           data.append(row_data)
    connection.close()
    return render(request,'Commandes/affichierCommades.html', {'resultat': data})