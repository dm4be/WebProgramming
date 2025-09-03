from django.urls import path, include 
from .views import (
    CarsListView, CarDetailView, CarsByTagView,
    CarCreateView, CarUpdateView, CarDeleteView,
    FilesUploadView, AboutSiteView, CarLikeView, CarFeatureToggleView
)



urlpatterns = [
    path('', CarsListView.as_view(), name='cars_index'),
    path("", include("users.urls")), 

    # формы/действия — СТАВИМ ВЫШЕ слага
    path('cars/add/', CarCreateView.as_view(), name='car_add'),
    path('cars/<slug:slug>/edit/', CarUpdateView.as_view(), name='car_edit'),
    path('cars/<slug:slug>/delete/', CarDeleteView.as_view(), name='car_delete'),
    path('cars/<slug:slug>/like/', CarLikeView.as_view(), name='car_like'),

    # страница по тегу (не под 'cars/...' чтобы не конкурировать со слагом)
    path('tag/<slug:tag_slug>/', CarsByTagView.as_view(), name='cars_by_tag'),

    # детальная — после специфичных путей
    path('cars/<slug:slug>/', CarDetailView.as_view(), name='car_detail'),

    # прочее
    path('upload/', FilesUploadView.as_view(), name='files_upload'),
    path('about/', AboutSiteView.as_view(), name='about'),
    path("cars/<slug:slug>/feature/", CarFeatureToggleView.as_view(), name="car_feature_toggle"),

    # пример базового View
    
]
