from django.core.management.base import BaseCommand
from langchain_chroma import Chroma
from core.services import EMBEDDING_MODEL_NAME, PERSIST_DIRECTORY
from langchain_ollama import OllamaEmbeddings
import os

class Command(BaseCommand):
    help = 'Inspects the ChromaDB database and lists all collections.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("--- Inspecting ChromaDB ---"))

        if not os.path.exists(PERSIST_DIRECTORY):
            self.stdout.write(self.style.ERROR(f"Database directory not found at: {PERSIST_DIRECTORY}"))
            return

        try:
            # We need to initialize the client to connect to the database
            # We don't need a real embedding function just to list collections,
            # but initializing the client this way is standard.
            client = Chroma(
                persist_directory=PERSIST_DIRECTORY,
                embedding_function=OllamaEmbeddings(model=EMBEDDING_MODEL_NAME) # A dummy instance to make the client work
            )

            collections = client._client.list_collections()

            if not collections:
                self.stdout.write(self.style.WARNING("No collections found in the database."))
            else:
                self.stdout.write(self.style.SUCCESS(f"Found {len(collections)} collection(s):"))
                for collection in collections:
                    # Get the number of items in each collection
                    item_count = client._client.get_collection(name=collection.name).count()
                    self.stdout.write(f"- Collection Name: '{collection.name}', Items: {item_count}")
        
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"An error occurred while inspecting ChromaDB: {e}"))