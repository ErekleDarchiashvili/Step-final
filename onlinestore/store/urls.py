from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("product/<int:product_id>/", views.product_detail_page, name="product_detail_page"),
    path("cart/", views.cart_page, name="cart_page"),

    path("api/products/", views.api_products, name="api_products"),
    path("api/products/<int:product_id>/", views.api_product_detail, name="api_product_detail"),
    path("api/products/<int:product_id>/add-review/", views.api_add_review, name="api_add_review"),

    path("api/cart/", views.api_cart, name="api_cart"),
    path("api/cart/add/<int:product_id>/", views.api_add_to_cart, name="api_add_to_cart"),
    path("api/cart/update/<int:item_id>/", views.api_update_cart_quantity, name="api_update_cart_quantity"),
    path("api/cart/delete/<int:item_id>/", views.api_delete_cart_item, name="api_delete_cart_item"),
]