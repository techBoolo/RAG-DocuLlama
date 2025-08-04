
# core/views.py
from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from .models import Document
from .services import extract_text_from_pdf, chunk_text, create_and_store_embeddings
from django.http import StreamingHttpResponse, HttpResponseForbidden

# core/views.py
from .services import retrieve_relevant_chunks, generate_answer

def home_view(request):
    documents = Document.objects.all()
    context = {'documents': documents}

    if request.method == 'GET':
        documents = Document.objects.all()
        context = {'documents': documents}
        return render(request, 'core/home.html', context)
    
    if request.method == 'POST':
        question = request.POST.get('question')
        document_id = request.POST.get('document_id')
        
        # # Add the submitted data back to the context to repopulate the form
        # context['question'] = question
        # if document_id:
        #     context['selected_document_id'] = int(document_id)

        if question and document_id:
            try:
                collection_name = f"doc_{document_id}"
                retrieved_chunks = retrieve_relevant_chunks(question, collection_name)
                
                answer_generator = generate_answer(question, retrieved_chunks)

                return StreamingHttpResponse(answer_generator, content_type="text/plain")
                # context['answer'] = answer

            except Exception as e:
                # THIS IS THE MOST IMPORTANT PART FOR DEBUGGING
                # messages.error(request, f"An error occurred: {e}")
                return StreamingHttpResponse("An error occurred.", status=500)
        else:
            messages.warning(request, "Please select a document and ask a question.")

    # return render(request, 'core/home.html', context)
        return StreamingHttpResponse("Missing question or document ID.", status=400)


# ... (keep the existing home_view) ...

# def admin_upload_view(request):
#     if 'password' not in request.POST or request.POST.get('password') != settings.ADMIN_PASSWORD:
#         # On GET request, or if POST password is wrong, show the password form
#         # You can create a simple password.html template or just render a basic response.
#         # For simplicity, we'll embed the form here.
#         if request.method == 'POST':
#             # If it was a POST and password was wrong, show an error message
#             return HttpResponseForbidden("<h1>Password is incorrect.</h1><a href='/manage/upload/'>Try again</a>")
        
#         # On GET, just show the password entry form
#         return render(request, 'core/password_form.html')
    
#     if request.method == 'POST':
#         title = request.POST.get('title')
#         file = request.FILES.get('file')
#         if title and file:
#           document = Document.objects.create(title=title, file=file)
#           try:
#                 # This runs synchronously. For large files in production,
#                 # this should be offloaded to a background task (e.g., with Celery).
                
#                 # 2. Get the path of the saved file
#             file_path = document.file.path
                
#                 # 3. Use the database object's ID as the unique ID for ChromaDB
#             document_id_for_chroma = f"doc_{document.id}"

#                 # 4. Run the full ingestion pipeline from our services
#             text = extract_text_from_pdf(file_path)
#             chunks = chunk_text(text)
#             create_and_store_embeddings(chunks, document_id_for_chroma)
                
#                 # Add a success message for the user
#             messages.success(request, f"Document '{document.title}' uploaded and indexed successfully!")

#           except Exception as e:
#                 # If anything goes wrong in the pipeline, inform the user
#             messages.error(request, f"An error occurred while processing the document: {e}")
#                 # Optionally, delete the document object if indexing fails
#             document.delete()
#             # Redirect to the same page to show the form again after success
#           return redirect('manage_upload') 
    
#     return render(request, 'core/manage_upload.html', {'password': settings.ADMIN_PASSWORD})

def admin_upload_view(request):
    # Check if the user is already authenticated via session
    if not request.session.get('is_admin_authenticated', False):
        # If not authenticated, handle password submission
        if request.method == 'POST':
            password = request.POST.get('password')
            if password == settings.ADMIN_PASSWORD:
                # Password is correct. Set the session variable and redirect.
                request.session['is_admin_authenticated'] = True
                return redirect('manage_upload')
            else:
                # Password was wrong, show error.
                messages.error(request, "The password you entered was incorrect.")
                return render(request, 'core/password_form.html')
        
        # If it's a GET request, just show the password form
        return render(request, 'core/password_form.html')

    # --- If we reach this point, the user is authenticated via session ---
    
    # Handle the file upload POST request
    if request.method == 'POST':
        title = request.POST.get('title')
        file = request.FILES.get('file')

        if title and file:
            document = Document.objects.create(title=title, file=file)
            try:
                file_path = document.file.path
                document_id_for_chroma = f"doc_{document.id}"
                text = extract_text_from_pdf(file_path)
                chunks = chunk_text(text)
                create_and_store_embeddings(chunks, document_id_for_chroma)
                messages.success(request, f"Document '{document.title}' uploaded and indexed successfully!")
            except Exception as e:
                messages.error(request, f"Error processing document: {e}")
                document.delete()
        
        # After processing the upload, redirect back to the same page
        # This follows the Post/Redirect/Get pattern
        return redirect('manage_upload')

    # If it's a GET request (and user is authenticated), just show the upload form
    return render(request, 'core/manage_upload.html')

def admin_logout_view(request):
    """
    Logs the admin out by deleting the session key.
    """
    try:
        # Check if the key exists and delete it
        if 'is_admin_authenticated' in request.session:
            del request.session['is_admin_authenticated']
            messages.success(request, "You have been successfully logged out.")
    except KeyError:
        # This case handles if someone visits the URL without being logged in.
        # It's good practice to handle it, but it won't do anything.
        pass
    
    # Redirect to the homepage after logging out
    return redirect('home')