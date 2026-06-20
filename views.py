from django.shortcuts import render, redirect

from .forms import RegisterForm

from django.contrib.auth.decorators import login_required
from .forms import ProfileUpdateForm

from .models import Post
from .forms import PostForm

from django.contrib.auth import logout

from .models import (
    Post,
    Like,
    Comment
)

from .forms import (
    PostForm,
    CommentForm
)

from django.contrib.auth.models import User
from .models import Follow


def home(request):

    posts = Post.objects.all().order_by(
        '-created_at'
    )

    if request.user.is_authenticated:

        suggested_users = User.objects.exclude(
            id=request.user.id
        )[:5]

    else:

        suggested_users = User.objects.all()[:5]

    return render(
        request,
        'home.html',
        {
            'posts': posts,
            'suggested_users': suggested_users
        }
    )


def register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect('login')

    else:

        form = RegisterForm()

    return render(
        request,
        'register.html',
        {'form': form}
    )

@login_required
def profile(request):

    posts = Post.objects.filter(
        user=request.user
    ).order_by(
        '-created_at'
    )

    return render(
        request,
        'profile.html',
        {
            'posts': posts
        }
    )


@login_required
def edit_profile(request):

    if request.method == 'POST':

        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user.profile
        )

        if form.is_valid():

            form.save()

            return redirect('profile')

    else:

        form = ProfileUpdateForm(
            instance=request.user.profile
        )

    return render(
        request,
        'edit_profile.html',
        {'form': form}
    )

@login_required
def create_post(request):

    if request.method == 'POST':

        form = PostForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            post = form.save(
                commit=False
            )

            post.user = request.user

            post.save()

            return redirect('home')

    else:

        form = PostForm()

    return render(
        request,
        'create_post.html',
        {
            'form': form
        }
    )


@login_required
def like_post(request, post_id):

    post = Post.objects.get(
        id=post_id
    )

    like = Like.objects.filter(
        post=post,
        user=request.user
    )

    if like.exists():

        like.delete()

    else:

        Like.objects.create(
            post=post,
            user=request.user
        )

    return redirect('home')

@login_required
def add_comment(request, post_id):

    post = Post.objects.get(
        id=post_id
    )

    if request.method == 'POST':

        text = request.POST.get(
            'text'
        )

        Comment.objects.create(
            post=post,
            user=request.user,
            text=text
        )

    return redirect('home')

@login_required
def user_profile(request, user_id):

    profile_user = User.objects.get(
        id=user_id
    )

    posts = Post.objects.filter(
        user=profile_user
    ).order_by(
        '-created_at'
    )

    is_following = Follow.objects.filter(
        follower=request.user,
        following=profile_user
    ).exists()

    context = {

        'profile_user': profile_user,
        'posts': posts,
        'is_following': is_following

    }

    return render(
        request,
        'user_profile.html',
        context
    )

@login_required
def follow_user(request, user_id):

    target_user = User.objects.get(
        id=user_id
    )

    if target_user != request.user:

        follow = Follow.objects.filter(
            follower=request.user,
            following=target_user
        )

        if follow.exists():

            follow.delete()

        else:

            Follow.objects.create(
                follower=request.user,
                following=target_user
            )

    return redirect(
        'user_profile',
        user_id=user_id
    )


def logout_user(request):

    logout(request)

    return redirect('home')

def search_users(request):

    query = request.GET.get('q', '')

    users = User.objects.filter(
        username__icontains=query
    )

    return render(
        request,
        'search.html',
        {
            'users': users,
            'query': query
        }
    )