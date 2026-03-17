from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Product, Review, CartItem
import json


def home(request):
    return render(request, "store/home.html")


def product_detail_page(request, product_id):
    return render(request, "store/detail.html", {"product_id": product_id})


def cart_page(request):
    return render(request, "store/cart.html")


def product_to_dict(product):
    return {
        "id": product.id,
        "name": product.name,
        "price": float(product.price),
        "image": product.image,
        "description": product.description,
        "category": product.category,
        "subcategory": product.subcategory,
        "brand": product.brand,
        "rating": product.average_rating(),
        "review_count": product.review_count(),
    }


def cart_item_to_dict(item):
    return {
        "id": item.id,
        "product_id": item.product.id,
        "name": item.product.name,
        "image": item.product.image,
        "price": float(item.product.price),
        "rating": item.product.average_rating(),
        "review_count": item.product.review_count(),
        "quantity": item.quantity,
        "subtotal": float(item.subtotal()),
    }


def api_products(request):
    products = Product.objects.all()

    search = request.GET.get("search", "")
    category = request.GET.get("category", "")
    subcategory = request.GET.get("subcategory", "")
    brand = request.GET.get("brand", "")
    max_price = request.GET.get("price", "")
    min_rating = request.GET.get("rating", "")

    if search:
        products = products.filter(name__icontains=search)

    if category:
        products = products.filter(category__iexact=category)

    if subcategory:
        products = products.filter(subcategory__iexact=subcategory)

    if brand:
        products = products.filter(brand__iexact=brand)

    if max_price:
        products = products.filter(price__lte=max_price)

    result = []
    for product in products:
        if min_rating:
            if product.average_rating() < float(min_rating):
                continue
        result.append(product_to_dict(product))

    return JsonResponse(result, safe=False)


def api_product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    reviews = []
    for review in product.reviews.all():
        reviews.append({
            "first_name": review.first_name,
            "last_name": review.last_name,
            "rating": review.rating,
            "text": review.text,
        })

    data = product_to_dict(product)
    data["reviews"] = reviews

    return JsonResponse(data)


@csrf_exempt
def api_add_review(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        data = json.loads(request.body)

        Review.objects.create(
            product=product,
            first_name=data["first_name"],
            last_name=data["last_name"],
            rating=int(data["rating"]),
            text=data["text"]
        )

        return JsonResponse({"message": "Review added successfully"})

    return JsonResponse({"error": "Invalid request"}, status=400)


def api_cart(request):
    cart_items = CartItem.objects.all()
    items = [cart_item_to_dict(item) for item in cart_items]
    total = sum(item.subtotal() for item in cart_items)

    return JsonResponse({
        "items": items,
        "total": float(total)
    })


@csrf_exempt
def api_add_to_cart(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        cart_item, created = CartItem.objects.get_or_create(product=product)

        if not created:
            cart_item.quantity += 1
            cart_item.save()

        return JsonResponse({"message": "Added to cart"})

    return JsonResponse({"error": "Invalid request"}, status=400)


@csrf_exempt
def api_update_cart_quantity(request, item_id):
    if request.method == "POST":
        item = get_object_or_404(CartItem, id=item_id)
        data = json.loads(request.body)
        action = data.get("action")

        if action == "increase":
            item.quantity += 1
            item.save()

        elif action == "decrease":
            item.quantity -= 1
            if item.quantity <= 0:
                item.delete()
                return JsonResponse({"message": "Item removed"})
            item.save()

        return JsonResponse({"message": "Quantity updated"})

    return JsonResponse({"error": "Invalid request"}, status=400)


@csrf_exempt
def api_delete_cart_item(request, item_id):
    if request.method == "POST":
        item = get_object_or_404(CartItem, id=item_id)
        item.delete()
        return JsonResponse({"message": "Item deleted"})

    return JsonResponse({"error": "Invalid request"}, status=400)