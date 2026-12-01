from django.shortcuts import render

from django.http import HttpResponse

from .models import MainMenu

from .forms import BookForm

from django.http import HttpResponseRedirect

from .models import Book

from django.views.generic.edit import CreateView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest
from django.shortcuts import get_object_or_404, redirect
from .models import Favorite

from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect

from .forms import RatingForm
from .models import Rating

# Create your views here.

'''
def index(request):
    return HttpResponse("<h1 align='center'> Hello World </h1> \
                         <h2>This is a try<h2> \
                         This is a test \
                        ")
'''


'''
def index(request):
    return render(request, 'base.html')
'''


def index(request):
    recent_books = Book.objects.order_by('-id')[:6]
    for b in recent_books:
        b.pic_path = b.picture.url[14:]
    return render(request,
                  'bookMng/index.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'recent_books': recent_books,
                  })


def postbook(request):
    submitted = False
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            #form.save()
            book = form.save(commit=False)
            try:
                book.username = request.user
            except Exception:
                pass
            book.save()
            return HttpResponseRedirect('/postbook?submitted=True')
    else:
        form = BookForm()
        if 'submitted' in request.GET:
            submitted = True
    return render(request,
                  'bookMng/postbook.html',
                  {
                      'form': form,
                      'item_list': MainMenu.objects.all(),
                      'submitted': submitted
                  })


def displaybooks(request):
    books = Book.objects.all()
    for b in books:
        b.pic_path = b.picture.url[14:]
    return render(request,
                  'bookMng/displaybooks.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'books': books
                  })

@login_required
def mybooks(request):
    books = Book.objects.filter(username=request.user)
    for b in books:
        b.pic_path = b.picture.url[14:]
    favorites = Book.objects.filter(favorite__user=request.user)
    for b in favorites:
        b.pic_path = b.picture.url[14:]
    return render(request,
                  'bookMng/mybooks.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'books': books,
                      'favorites': favorites,
                  })


def book_detail(request, book_id):
    book = Book.objects.get(id=book_id)

    book.pic_path = book.picture.url[14:]

    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, book = book).exists()
    else:
        is_favorite = False

    return render(request,
                  'bookMng/book_detail.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'book': book,
                      'is_favorite': is_favorite,
                  })


class Register(CreateView):
    template_name = 'registration/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('register-success')

    def form_valid(self, form):
        form.save()
        return HttpResponseRedirect(self.success_url)


def book_delete(request, book_id):
    book = Book.objects.get(id=book_id)
    book.delete()

    return render(request,
                  'bookMng/book_delete.html',
                  {
                      'item_list': MainMenu.objects.all(),
                  })
@login_required
def toggle_favorite(request: HttpRequest, book_id: int)->HttpResponseRedirect:
    book: Book = get_object_or_404(Book, id = book_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, book=book)
    if not created:
        favorite.delete()
    return redirect('book_detail',book_id = book.id)


@login_required
def rate(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    existing_rating = Rating.objects.filter(
        book=book,
        user=request.user
    ).first()

    if request.method == 'POST':
        form = RatingForm(request.POST)

        if form.is_valid():
            Rating.objects.update_or_create(
                book=book,
                user=request.user,
                defaults={
                    'score': form.cleaned_data['score']
                }
            )

            return redirect('rate', book_id=book.id)
    else:
        form = RatingForm(
            initial={
                'score': (
                    existing_rating.score
                    if existing_rating else ''
                )
            }
        )

    ratings = book.ratings.all()
    average_rating = ratings.aggregate(
        average=Avg('score')
    )['average']

    return render(
        request,
        'bookMng/rate.html',
        {
            'item_list': MainMenu.objects.all(),
            'book': book,
            'form': form,
            'average_rating': average_rating,
            'rating_count': ratings.count(),
            'existing_rating': existing_rating,
        }
    )

def findbooks(request):
    search_query = request.GET.get('search', '')

    if search_query:
        books = Book.objects.filter(
            name__icontains=search_query
        )
    else:
        books = Book.objects.none()
    for b in books:
        b.pic_path = b.picture.url[14:]

    return render(
        request,
        'bookMng/findbooks.html',
        {
            'books': books,
            'search_query': search_query,
            'item_list': MainMenu.objects.all()
        }
    )

def aboutus(request):
    return render(request, 'bookMng/aboutus.html', {
        'item_list': MainMenu.objects.all()
    })

def add_to_cart(request, book_id):
    get_object_or_404(Book, id=book_id)
    cart = request.session.get('cart', [])
    if book_id not in cart:
        cart.append(book_id)
    request.session['cart'] = cart
    return redirect('view_cart')


def view_cart(request):
    cart = request.session.get('cart', [])
    cart_books = Book.objects.filter(id__in=cart)
    total_price = 0
    for b in cart_books:
        b.pic_path = b.picture.url[14:]
        total_price += b.price

    return render(
        request,
        'bookMng/cart.html',
        {
            'item_list': MainMenu.objects.all(),
            'cart_books': cart_books,
            'total_price': total_price,
        }
    )


def remove_from_cart(request, book_id):
    cart = request.session.get('cart', [])
    if book_id in cart:
        cart.remove(book_id)
    request.session['cart'] = cart
    return redirect('view_cart')


def clear_cart(request):
    request.session['cart'] = []
    return redirect('view_cart')