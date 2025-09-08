from django.shortcuts import render
from restaurant.models import CustomUser
from django.http import HttpResponse
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect
import json
from django.core.mail import send_mail
from .models import Contact , Reservation
from django.templatetags.static import static
# Create your views here.
from django.middleware.csrf import get_token

def get_csrf_token(request):
    if request.method == 'GET':
        csrf_token = get_token(request)
        return JsonResponse({'csrfToken': csrf_token})
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    
def dashbord(request):
    return render(request,'pages/dashbord.html')
from .models import Produit
def login(request):
    images = Produit.objects.all()
    return render(request, 'login.html', {'images': images})
from django.http import HttpResponse

def login_user(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        with connection.cursor() as cursor:
            cursor.execute("SELECT password FROM restaurant_customuser WHERE email = %s", [email])
            resultat = cursor.fetchone()
            if resultat and password == resultat[0]:
                request.session['active'] = True
                return redirect('/dashbord/')
            else :
                request.session['active'] = False  
    return HttpResponse('erreur')


def register(request):
    return render(request,'register.html')

def createUser(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if CustomUser.objects.filter(email=email).exists():
            return HttpResponse('Un utilisateur avec cette adresse e-mail existe déjà.')
        nouveau_client = CustomUser(email=email, nom=nom, password=password)
        nouveau_client.save()
        return redirect('/dashbord/')


def readProduit(request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT *  FROM restaurant_produit ")
            resultat = cursor.fetchall()
            data = []
            for row in resultat:
               columns = [col[0] for col in cursor.description]
               row_data = dict(zip(columns, row))
               data.append(row_data)
        connection.close()
        return render(request,'produit/read.html', {'resultat': data})
    


def createProduit(request):
        if request.method == 'GET':
            return render(request, 'produit/create.html')
        elif request.method == 'POST':
            nom = request.POST.get('nom')
            description = request.POST.get('description')
            prix_old = request.POST.get('prix_old')
            prix_new = request.POST.get('prix_new')
            categorie = request.POST.get('categorie')
            try:
                with connection.cursor() as cursor:
                        sql = "INSERT INTO restaurant_produit (nom, description, prix_old, prix_new, categorie) VALUES (%s, %s, %s, %s, %s)"
                        cursor.execute(sql, (nom, description, prix_old, prix_new, categorie))
                connection.commit()
            finally:
                connection.close()
    
def editProduit(request):
    if request.session.get('active'):
        if request.method == 'GET':
            id = request.GET.get('id')
            with connection.cursor() as cursor:
                cursor.execute("SELECT *  FROM restaurant_produit where id = %s", [id] )
                resultat = cursor.fetchall()
                data = []
                for row in resultat:
                    columns = [col[0] for col in cursor.description]
                    row_data = dict(zip(columns, row))
                    data.append(row_data)
                connection.close()
                return render(request, 'produit/edit.html', {'resultat': data})

        elif request.method == 'POST':
            id = request.POST.get('id')  # Assuming 'id' is passed as a hidden input in the form
            nom = request.POST.get('nom')
            description = request.POST.get('description')
            prix_old = request.POST.get('prix_old')
            prix_new = request.POST.get('prix_new')
            categorie = request.POST.get('categorie')
            try:
                with connection.cursor() as cursor:
                    sql = """
                        UPDATE restaurant_produit
                        SET nom = %s, description = %s, prix_old = %s, prix_new = %s, categorie = %s
                        WHERE id = %s
                    """
                    cursor.execute(sql, [nom, description, prix_old, prix_new, categorie, id])
                connection.commit()
            finally:
                connection.close()
        return redirect('/produit/') 
    else:
        return redirect('/login/')


def deleteProduit(request):
    if request.method == 'POST':
        id = request.POST.get('id')
        with connection.cursor() as cursor:
            cursor.execute("Delete  FROM restaurant_produit WHERE id = %s", [id])
            return redirect('/produit/')
        
        
def createUser(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if CustomUser.objects.filter(email=email).exists():
            return HttpResponse('Un utilisateur avec cette adresse e-mail existe déjà.')

        nouveau_client = CustomUser(email=email, nom=nom, password=password)
        nouveau_client.save()
        return HttpResponse('Utilisateur créé avec succès !')
    


def getproduits(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, nom, description, prix_old, prix_new,  categorie ,photo FROM restaurant_produit")
        results = cursor.fetchall()
        
        # Format the results as key-value pairs
        produits = [{'id': row[0], 'nom': row[1], 'description': row[2], 'prix_old': str(row[3]), 'prix_new': str(row[4]), 'categorie': row[5] ,'photo':row[6]} for row in results]

        # Convert the data to JSON format
        produits_text = json.dumps(produits, indent=4)

        return HttpResponse(produits_text, content_type='text/plain')   
    
def SauvgaderCommande(request):
    email = request.GET.get('email')
    total = request.GET.get('total')
    nom = request.GET.get('nom')
    adresse = request.GET.get('adresse')

    
    with connection.cursor() as cursor:
        cursor.execute("INSERT INTO restaurant_commande (email,total,nom_client,nom_commande,adresse,statut) VALUES (%s, %s,%s, %s,%s,%s)", [email, total,nom,nom,adresse,'En cours'])
        id_commande = cursor.lastrowid

    # Récupérer les produits de la requête GET
    produits = json.loads(request.GET.get('produit'))

    # Insérer chaque produit dans la table commande_produit
    for produit in produits:
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO restaurant_produitcommande (commande_id, produit_code, produit_nom, quantite, prix_unitaire, total) VALUES (%s, %s, %s, %s, %s, %s)",
                           [id_commande, produit['code'], produit['nom'], produit['quantite'], produit['price'], produit['total']])

    # Construire le tableau HTML pour les produits
    produits_html = ""
    for produit in produits:
        produits_html += f"""
        <tr>
            <td>{produit['nom']}</td>
            <td>{produit['quantite']}</td>
            <td>{produit['price']}</td>
            <td>{produit['total']}</td>
        </tr>
        """

    # Construire le corps de l'email
    produits_html = ""
    for produit in produits:
        produits_html += f"""
        <tr>
            <td>{produit['nom']}</td>
            <td>{produit['quantite']}</td>
            <td>{produit['price']}</td>
            <td>{produit['total']}</td>
        </tr>
        """

    # URL du logo
    logo_url = request.build_absolute_uri(static('img/logo.png'))

    # Construire le corps de l'email
    email_body = f"""
    <html>
        <head>
            <style>
                body {{
                    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                    line-height: 1.6;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                    border: 1px solid #eaeaea;
                    border-radius: 5px;
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 20px;
                }}
                .header img {{
                    max-width: 150px;
                }}
                .btn {{
                    display: inline-block;
                    padding: 10px 20px;
                    margin: 10px 0;
                    font-size: 16px;
                    color: #fff;
                    background-color: #007bff;
                    border-color: #007bff;
                    text-align: center;
                    text-decoration: none;
                    border-radius: 5px;
                }}
                table {{
                    width: 100%;
                    margin-bottom: 20px;
                    border-collapse: collapse;
                }}
                table th, table td {{
                    padding: 8px;
                    border: 1px solid #eaeaea;
                    text-align: left;
                }}
                table th {{
                    background-color: #f8f9fa;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                   <a  href="http://127.0.0.1:5809/" ><img src="{logo_url}" alt="Restaurant Logo"></a>
                </div>
                <p>Merci pour votre commande. Voici les détails :</p>
                <table>
                    <thead>
                        <tr>
                            <th>Nom Produit</th>
                            <th>Quantité</th>
                            <th>Prix Unitaire</th>
                            <th>Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {produits_html}
                    </tbody>
                </table>
                <p>Total de la commande numéro  {id_commande } est :{total} </p>
                <a href="http://127.0.0.1:5809/getCommandes/{id_commande}/" class="btn">Voir la commande</a>
            </div>
        </body>
    </html>
    """
    send_mail(
        'Votre commande chez 1machi',
        '',
        'your_email',
        [email],
        fail_silently=False,
        html_message=email_body
    )
    return redirect(f'/getCommandes/{id_commande}/')





def envoyerMessage(request):
    
    if request.method == 'GET':
        csrf_token = get_token(request)
        
        # Récupérer les données du formulaire
        nom = request.GET.get('nom', '')
        email = request.GET.get('email', '')
        sujet = request.GET.get('sujet', '')
        message = request.GET.get('message', '')
        
        # Créer un nouveau commentaire
        nouveau_commentaire = Contact.objects.create(
            nom=nom,
            email=email,
            sujet=sujet,
            message=message
        )
        sujet_confirmation = 'Confirmation de réception de votre message'
        message_confirmation = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    background-color: #f9f9f9;
                    color: #333;
                }}
                .container {{
                    width: 80%;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #fff;
                    border-radius: 10px;
                    box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
                }}
                h1 {{
                    color: #4CAF50;
                }}
                p {{
                    font-size: 16px;
                }}
                .footer {{
                    margin-top: 20px;
                    font-size: 12px;
                    color: #777;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Merci de nous avoir contactés, {nom}</h1>
                <p>Nous avons bien reçu votre message concernant :</p>
                <p><strong>Sujet :</strong> {sujet}</p>
                <p><strong>Message :</strong> {message}</p>
                <p>Nous reviendrons vers vous dès que possible.</p>
                <div class="footer">
                    <p>Merci pour votre confiance.</p>
                    <p>L'équipe de support</p>
                </div>
            </div>
        </body>
        </html>
        """
        send_mail(
            sujet_confirmation,
            '',
            'votre_email@example.com',  # Remplacez par votre adresse email
            [email],
            fail_silently=False,
            html_message=message_confirmation
        )
        return redirect('/')
        # Vous pouvez également retourner une réponse JSON pour indiquer que le message a été envoyé avec succès
    

def effectuerReservation(request):
        nom_restaurant = request.GET.get('nom_restaurant', '')
        nombre_personne = request.GET.get('nombre_personne', '')
        date = request.GET.get('date', '')
        time = request.GET.get('time', '')
        email = request.GET.get('email', '')

        nouveaurestaurant= Reservation.objects.create(
            nom_restaurant=nom_restaurant,
            nombre_personne=nombre_personne,
            date=date,
            time=time,
            email=email
        )
        sujet = 'Confirmation de votre réservation'
        message = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    background-color: #f9f9f9;
                    color: #333;
                    margin: 0;
                    padding: 0;
                }}
                .container {{
                    width: 80%;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #fff;
                    border-radius: 10px;
                    box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
                }}
                h1 {{
                    color: #4CAF50;
                }}
                p {{
                    font-size: 16px;
                    line-height: 1.5;
                }}
                ul {{
                    list-style-type: none;
                    padding: 0;
                }}
                li {{
                    font-size: 16px;
                    line-height: 1.5;
                    margin-bottom: 10px;
                }}
                .footer {{
                    margin-top: 20px;
                    font-size: 12px;
                    color: #777;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Confirmation de votre réservation</h1>
                <p>Bonjour,</p>
                <p>Nous vous confirmons votre réservation au <strong>{nom_restaurant}</strong>.</p>
                <p>Détails de la réservation :</p>
                <ul>
                    <li>Nombre de personnes : {nombre_personne}</li>
                    <li>Date : {date}</li>
                    <li>Heure : {time}</li>
                </ul>
                <p>Merci de votre confiance et à bientôt!</p>
                <div class="footer">
                    <p>Merci pour votre confiance.</p>
                    <p>L'équipe de réservation</p>
                </div>
            </div>
        </body>
        </html>
        """
        send_mail(
            sujet,
            '',
            'votre_email@example.com',  # Remplacez par votre adresse email
            [email],
            fail_silently=False,
            html_message=message
    )
        return redirect('/')
def affichierCommade(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT *  FROM restaurant_commande ")
        resultat = cursor.fetchall()
        data = []
        for row in resultat:
           columns = [col[0] for col in cursor.description]
           row_data = dict(zip(columns, row))
           data.append(row_data)
    connection.close()
    return render(request,'Commandes/affichierCommade.html', {'resultat': data})
    

def affichierDetailCommade(request,id):
        with connection.cursor() as cursor:
            cursor.execute("""
            SELECT c.id AS commande_id,
                c.total AS commande_total,
                c.email AS client_email,
                c.statut AS commande_statut,
                c.nom_client AS client_nom,
                c.nom_commande AS commande_nom,
                pc.id AS produitcommande_id,
                pc.produit_code AS produit_code,
                pc.produit_nom AS produit_nom,
                pc.quantite AS quantite,
                pc.prix_unitaire AS prix_unitaire,
                pc.total AS produit_total,
                p.photo AS produit_photo
                FROM restaurant_commande c 
                INNER JOIN restaurant_produitcommande pc 
                    ON c.id = pc.commande_id 
                left JOIN restaurant_produit p
                        ON pc.produit_code = p.id
                       where
                c.id = %s
        """, [id])
            resultat = cursor.fetchall()
            data = []
            for row in resultat:
               columns = [col[0] for col in cursor.description]
               row_data = dict(zip(columns, row))
               data.append(row_data)


        connection.close()
        return render(request,'Commandes/affichierCommade.html', {'resultat': data})

    

def getCommandes(request,id):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT c.id AS commande_id,
                c.total AS commande_total,
                c.email AS client_email,
                c.statut AS commande_statut,
                c.nom_client AS client_nom,
                c.nom_commande AS commande_nom,
                pc.id AS produitcommande_id,
                pc.produit_code AS produit_code,
                pc.produit_nom AS produit_nom,
                pc.quantite AS quantite,
                pc.prix_unitaire AS prix_unitaire,
                pc.total AS produit_total,
                p.photo AS produit_photo
                FROM restaurant_commande c 
                INNER JOIN restaurant_produitcommande pc 
                    ON c.id = pc.commande_id 
                left JOIN restaurant_produit p
                        ON pc.produit_code = p.id
                       where
                c.id = %s
        """, [id])
        resultat = cursor.fetchall()
        data = []
        for row in resultat:
           columns = [col[0] for col in cursor.description]
           row_data = dict(zip(columns, row))
           data.append(row_data)

        cursor.execute("SELECT * FROM restaurant_commande WHERE id = %s", [id])
        commande = []
        for row in cursor.fetchall():
            row_data = dict(zip(columns, row))
            commande.append(row_data)
    connection.close()
    return render(request,'Commandes/detailCommande.html', {'resultat': data , 'commande':commande})


def verifier(request):
    id = request.GET.get('id', '')
    return redirect(f'/getCommandes/{id}/')