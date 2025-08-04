Of course. Here is a detailed blueprint broken down into small, iterative
steps, culminating in a series of prompts designed to guide a code-generation
LLM through the entire implementation process.

### **Project Blueprint: A Phased Approach**

The development will proceed in five main phases, each building upon a stable
foundation from the previous one. This ensures we always have a working,
testable application.

**Phase 1: Project Foundation & Core Setup**
*   **Goal:** Establish the basic Django project structure, install
    dependencies, and confirm the server runs with a simple "Hello World" page.
This validates the environment.
*   **Key Steps:** Initialize Django, configure settings, create a core app,
    and define a single view and template.

**Phase 2: Building the RAG Pipeline (Backend Logic)**
*   **Goal:** Develop the core RAG logic in isolation from the web interface.
    We'll use a Django management command to test each component of the
pipeline. This is the most complex part, and it's critical to build it without
the distraction of a UI.
*   **Key Steps:** PDF parsing, text chunking, embedding generation, storage in
    ChromaDB, retrieval, and finally, answer generation with Llama 3. Each step
will be a function within a dedicated `services.py` file.

**Phase 3: The Administrator Interface**
*   **Goal:** Build the secure, custom interface for an administrator to manage
    documents.
*   **Key Steps:** Create Django models, views, and templates for the admin
    dashboard. Implement the file upload form. **Crucially, connect the upload
action to the RAG pipeline service built in Phase 2.** Finally, add delete
functionality and secure the interface.

**Phase 4: The Public User Interface**
*   **Goal:** Build the public-facing page where users can ask questions.
*   **Key Steps:** Create the main page view and template. Populate the
    document dropdown from the database. Wire up the question form to the
*query* part of our RAG service. Display the answer and its citations.

**Phase 5: Advanced Features & Refinements**
*   **Goal:** Enhance the user experience with real-time response streaming.
*   **Key Steps:** Modify the user-facing view to use Django's
    `StreamingHttpResponse`, providing the "typing" effect for the answer. This
is the final polish on a fully functional application.

---

### **Prompts for the Code-Generation LLM**

Here is the series of prompts to build the project. Each prompt is designed to
be a self-contained, incremental step.

#### **Phase 1: Project Foundation**

**Prompt 1: Initial Project Setup**

**Context:** This is the first step. We need to create the Django project and a
single application to hold our core logic. We will also create the initial
files for dependencies and environment variables.

**Goal:** Initialize the Django project, create a `core` app, and set up
essential files.

```text
Create a new Django project named `docullama`. Inside this project,
create a Django app named `core`.

Then, create the following empty files:
1.  A `requirements.txt` file in the project root.
2.  A `.env` file in the project root.
3.  A `.gitignore` file, pre-populated with common Python and Django ignores.

The final directory structure should look something like this:
docullama/
├── .env
├── .gitignore
├── docullama/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── core/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── migrations/
│   ├── models.py
│   ├── tests.py
│   └── views.py
├── manage.py
└── requirements.txt
```

**Prompt 2: Dependencies and "Hello World" View**

**Context:** Now that the structure is in place, we will populate the
`requirements.txt` file, install the dependencies, and create a simple "Hello
World" page to verify that the Django server is running correctly.

**Goal:** Define dependencies, configure the project to use the `core` app, and
create a basic view that renders a "Hello World" template.

```text
You are working on the `docullama` we just created.

1.  **Update `requirements.txt`** with the following content:
    ```
    django
    python-dotenv
    langchain
    langchain-community
    chromadb
    sentence-transformers
    PyMuPDF
    unstructured[pdf]
    ```

2.  **Update `docullama/settings.py`**:
    *   Add `'core'` to the `INSTALLED_APPS` list.
    *   Import `os` and `dotenv` at the top and load the `.env` file.

3.  **Create `core/urls.py`**:
    *   Define a URL pattern for the root path (`''`) that points to a view
        named `home_view`.

4.  **Update `docullama/urls.py`**:
    *   Include the `core.urls` in the main project's `urlpatterns`.

5.  **Create `core/views.py`**:
    *   Create a simple function-based view named `home_view` that renders a
        template called `core/home. html`.

6.  **Create the template file `core/templates/core/home.html`**:
    *   This HTML file should have a simple `<h1>Hello, World!</h1>` tag
        inside.
```

---

#### **Phase 2: The RAG Pipeline (Backend Service)**

**Prompt 3: RAG Service Structure and PDF Parsing**

**Context:** We will now build the core logic. To keep our code clean, we will
create a `services.py` file inside the `core` app. This is where the entire RAG
pipeline will live. The first step is to create a function that can read a PDF
file and extract its text content.

**Goal:** Create a `services.py` file and implement the first function,
`extract_text_from_pdf`, using `PyMuPDF`.

```text
In the `core` app of our `docullama`, create a new file named
`services.py`.

Inside `core/services.py`, create a Python function
`extract_text_from_pdf(pdf_path)`. This function should:
1.  Accept the file path to a PDF as an argument.
2.  Use the `fitz` library (from PyMuPDF) to open the PDF.
3.  Iterate through each page, extract the raw text, and append it to a single
    string.
4.  Return the complete text content of the PDF.
5.  Include basic error handling for cases where the file path is invalid.
```

**Prompt 4: Text Chunking**

**Context:** The text we extracted is too large to be used as context. We now
need to chunk it into smaller, semantically coherent pieces. We will add a new
function to our service for this.

**Goal:** Add a function `chunk_text` to `core/services.py` that splits text
into smaller documents using `RecursiveCharacterTextSplitter`.

```text
Modify the `core/services.py` file.

1.  Import `RecursiveCharacterTextSplitter` from `langchain.text_splitter`.
2.  Create a new function `chunk_text(text)`.
3.  This function should accept a large string of text as input.
4.  Inside the function, initialize `RecursiveCharacterTextSplitter` with
    appropriate parameters (e.g., `chunk_size=1000`, `chunk_overlap=200`).
5.  Use the splitter to create and return a list of chunked `Document` objects
    from the input text.
```

**Prompt 5: Embedding and Storing in ChromaDB**

**Context:** We now have our text chunks. The next step is to convert them into
vector embeddings and store them in our ChromaDB vector store. We'll create a
function that takes our chunks and a document ID, and handles the entire
indexing process.

**Goal:** Add a function `create_and_store_embeddings` to `core/services.py`.
This function will initialize the embedding model, connect to ChromaDB, and
store the vectorized chunks.

```text
Modify the `core/services.py` file.

1.  Import `Chroma` from `langchain_community.vectorstores` and
    `OllamaEmbeddings` from `langchain_community.embeddings`.
2.  Create a new function `create_and_store_embeddings(chunks, document_id)`.
3.  Inside the function:
    *   Initialize the embedding model: `embeddings =
        OllamaEmbeddings(model=EMBEDDING_MODEL_NAME)`.
    *   Initialize the ChromaDB client, configured to persist data to a local
        directory (e.g., `./chroma_db`).
    *   Use the `Chroma.from_documents()` method to create the vector store.
    *   Pass the `chunks` to it, use the `embeddings` model we initialized.
    *   Crucially, set the `collection_name` parameter to the `document_id` to
        ensure each document has its own isolated collection in ChromaDB.
    *   Add a print statement to confirm that the process is complete.
```

**Prompt 6: Retrieval and Generation Logic**

**Context:** This is the final step of the backend logic. We need functions to
retrieve relevant chunks for a given question and then use the Llama 3 model to
generate an answer based on that context.

**Goal:** Add two new functions to `core/services.py`:
`retrieve_relevant_chunks` and `generate_answer`.

```text
Modify the `core/services.py` file. For the Llama 3 generation, we'll use a
placeholder function for now to avoid dealing with model loading.

1.  Create a function `retrieve_relevant_chunks(question, document_id)`.
    *   It should accept a user's question and the `document_id` (which is the
        Chroma collection name).
    *   Initialize the same `HuggingFaceEmbeddings` model and `Chroma` client
        as in the previous step, this time connecting to the existing
collection specified by `document_id`.
    *   Use the vector store's `similarity_search()` method to find and return
        the top 3-4 most relevant chunks for the given question.

2.  Create a function `generate_answer(question, context_chunks)`.
    *   It should accept the original question and the list of retrieved
        `context_chunks`.
    *   Format the `context_chunks` into a single string.
    *   Create a prompt using an f-string:
        ```python
        prompt = f"""
        Use the following context to answer the question. If you cannot find
the answer in the context, say "I cannot find an answer to that question in the
selected document."

        Context:
        ---
        {formatted_context}
        ---

        Question: {question}

        Answer:
        """
        ```
    *   **For now, instead of calling a real LLM, simply return the formatted
        prompt.** This allows us to test the entire pipeline up to this point
without loading the large Llama 3 model. We will replace this with a real LLM
call later.
```

---

#### **Phase 3 & 4: Interfaces & Wiring**

This is where we'll start building the Django-specific parts and connecting
them to the service functions.

**Prompt 7: Django Models and Admin Upload View**

**Context:** We need a way to represent our uploaded documents in the database.
We also need to build the custom admin page for uploading them.

**Goal:** Create a `Document` model in `core/models.py`. Then, create the URL,
view, and template for a custom admin page where the administrator can upload a
new PDF file.

```text
You are working on the `docullama`.

1.  **In `core/models.py`**, create a Django model named `Document` with the
    following fields:
    *   `title`: A `CharField` to store the document's name.
    *   `file`: A `FileField` to store the uploaded PDF file.
    *   `uploaded_at`: A `DateTimeField` with `auto_now_add=True`.

2.  **In `core/urls.py`**, add a new path for `admin/upload/` that points to a
    view named `admin_upload_view`.

3.  **In `core/views.py`**, create the `admin_upload_view`.
    *   This view should handle both `GET` and `POST` requests.
    *   On `GET`, it should render a template named `core/admin_upload.html`.
    *   On `POST`, it should process a file upload form. Create a `Document`
        object with the uploaded file and title, and save it to the database.

4.  **Create the template `core/templates/core/admin_upload.html`**.
    *   This file should contain a simple HTML form with `method="POST"` and
        `enctype="multipart/form-data"`.
    *   The form needs an input for `title` (`<input type="text"
        name="title">`) and an input for the file (`<input type="file"
name="file">`).
    *   Include a submit button.
```

**Prompt 8: Integrating the RAG Pipeline with the Upload**

**Context:** Currently, our upload view just saves the file. We need to connect
it to the RAG pipeline we built in `services.py`.

**Goal:** Modify `admin_upload_view` so that after a document is saved, it
automatically triggers the full ingestion pipeline: text extraction, chunking,
and embedding storage.

```text
Modify the `admin_upload_view` in `core/views.py`.

1.  Import the service functions from `core.services`.
2.  After the `Document` object is successfully saved in the `POST` request
    logic:
    *   Get the file path of the saved PDF from the `document.file.path`.
    *   Generate a unique `document_id` for ChromaDB, for example by using
        `str(document.id)`.
    *   Call `extract_text_from_pdf()` with the file path.
    *   Call `chunk_text()` with the extracted text.
    *   Call `create_and_store_embeddings()` with the chunks and the
        `document_id`.
    *   After the pipeline completes, redirect the user back to the upload page
        or to a success page.
```

**Prompt 9: Building the Public-Facing Query Page**

**Context:** Now we need to create the main page for users. This will involve
creating a new view and template, populating the document dropdown, and
handling the question form submission.

**Goal:** Create the view and template for the `home_view`. The view will fetch
all documents for the dropdown and process the user's question, and the
template will display the form.

```text
Modify the `core` app.

1.  **Update `home_view` in `core/views.py`**:
    *   This view should now handle both `GET` and `POST` requests.
    *   On `GET`:
        *   Fetch all `Document` objects from the database.
        *   Pass this list of documents into the context for the template.
        *   Render `core/home.html`.
    *   On `POST`:
        *   Get the `document_id` and the `question` from the submitted form
            data.
        *   Call the service function `retrieve_relevant_chunks(question,
            document_id)`.
        *   Call the service function `generate_answer(question,
            retrieved_chunks)`.
        *   Pass the final `answer` back into the template context, along with
            the list of all documents (to re-render the dropdown).
        *   Render the `core/home.html` template.

2.  **Update `core/templates/core/home.html`**:
    *   Remove the "Hello, World!" placeholder.
    *   Create an HTML form with `method="POST"`.
    *   Add a `<select name="document_id">` dropdown. Iterate through the
        `documents` from the context to create an `<option>` for each one.
    *   Add a `<textarea name="question">` for the user's query.
    *   Add a submit button.
    *   Below the form, add a section to display the result. Use a Django `{%
        if answer %}` block to only show this section if an answer is present
in the context. Inside, display the `{{ answer }}`.
```

---

#### **Phase 5: Advanced Features**

**Prompt 10: Implementing Real-Time Streaming**

**Context:** The final user-facing feature is to stream the response. This
requires changing our view to use `StreamingHttpResponse` and modifying our
service function to be a generator that yields tokens.

**Goal:** Refactor the `generate_answer` service and the `home_view` to support
word-by-word streaming.

```text
This is a two-part change to enable streaming.

1.  **Modify `generate_answer` in `core/services.py`**:
    *   Change the function to be a generator by using the `yield` keyword.
    *   Inside the function, instead of returning the full prompt, simulate a
        streaming LLM by iterating through the words of the prompt and
`yield`ing each word one by one with a small `time.sleep()`.
    *   **This continues to act as a placeholder for the real Llama 3 call**,
        but now it mimics the streaming behavior. For example:
        ```python
        import time
        # ... inside generate_answer
        for word in prompt.split():
            yield word + " "
            time.sleep(0.05)
        ```

2.  **Modify `home_view` in `core/views.py`**:
    *   In the `POST` logic, after calling `generate_answer`, do not render a
        template.
    *   Instead, return a `StreamingHttpResponse` from `django.http`.
    *   The `StreamingHttpResponse` should be initialized with the generator
        function (`generate_answer(...)`) you just modified. Set the
`content_type` to `text/plain`.

**To make this work on the frontend, you'll need to add a small JavaScript
snippet to `home.html` that uses the `fetch` API to get the streamed response
and update the answer `<div>` in real-time.**
```

**Prompt 11: Final Integration - Admin Security and Real LLM**

**Context:** The final step is to secure the admin section and swap our
placeholder `generate_answer` function with a real Llama 3 call.

**Goal:** Protect the `admin_upload_view` with a hard-coded password from
`.env` and replace the placeholder generator with a real LLM call.

```text
This is the final wiring.

1.  **Secure the Admin View**:
    *   In `docullama/settings.py`, make sure `SECRET_KEY` and a new
        variable `ADMIN_PASSWORD` are loaded from the `.env` file.
    *   In `core/views.py`, create a simple decorator or add logic at the top
        of `admin_upload_view`. This logic should check a password submitted in
the request (e.g., via a query parameter or a simple form) against the
`settings.ADMIN_PASSWORD`. If it doesn't match, return an
`HttpResponseForbidden`.

2.  **Replace Placeholder Generator**:
    *   In `core/services.py`, modify the `generate_answer` function.
    *   Remove the `time.sleep` loop.
    *   Inside the function, load the actual Llama 3 model using a library like
        `ctransformers` or `langchain`.
    *   Instantiate the LLM with streaming enabled.
    *   Pass the formatted prompt to the LLM.
    *   The LLM's streaming output should be a generator. `yield from` the
        tokens produced by the LLM. This will pass the real-time output from
the model through your view to the user.
```
