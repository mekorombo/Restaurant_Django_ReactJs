from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views
urlpatterns = [
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('produit/', views.readProduit, name='produitread'),
    path('produit/create/', views.createProduit, name='produitcreate'),
    path('produit/edit/', views.editProduit, name='produitedit'),
    path('produit/delete/', views.deleteProduit, name='produitdelete'),
    path('create/user/', views.createUser, name='createUser'),
    path('login_user/', views.login_user, name='login_user'),
    path('dashbord/', views.dashbord, name='dashboard'),
    path('get_csrf_token/', views.get_csrf_token, name='get_csrf_token'),

    path('getproduits/', views.getproduits, name='getproduits'),
    path('SauvgaderCommande/', views.SauvgaderCommande, name='SauvgaderCommande'),


    path('envoyerMessage/', views.envoyerMessage, name='envoyerMessage'),
    path('effectuerReservation/', views.effectuerReservation, name='effectuerReservation'),





        
    path('affichierCommade/', views.affichierCommade, name='affichierCommade'),
    path('affichierDetailCommade/<int:id>/', views.affichierDetailCommade, name='affichierDetailCommade'),
    path('getCommandes/<int:id>/', views.getCommandes, name='getCommandes'),

    path('verifier/', views.verifier, name='verifier'),


    

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)