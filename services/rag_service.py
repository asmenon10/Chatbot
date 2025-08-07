import os
import glob
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

from config import settings

class QantasPolicyRAG:
    """
    The base for the entire RAG stuff and workflow
    """
    def __init__(self):
        self.llm = AzureChatOpenAI(
            azure_deployment="gpt-35-turbo",
            api_version="2023-06-01-preview",
            api_key=settings.AZURE_OPENAI_API_KEY,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            temperature=0.3,
            max_tokens=150, # for short answers, long ones I can't afford
        )
        self.embeddings = AzureOpenAIEmbeddings(
            azure_deployment="text-embedding-ada-002",
            api_version="2023-06-01-preview",
            api_key=settings.AZURE_OPENAI_API_KEY,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        )
        self.vectorstore = None
        self.qa_chain = None
        self._initialize_rag()

# maybe think of creating a different module for just embedding the data as doing it from 
# module seems pretty dumb
    def _load_policy_documents(self) -> List[Document]:
        """Loads policy documents dynamically from the 'policy_docs' directory."""
        docs_path = os.path.join(os.path.dirname(__file__), '..', 'policy_docs', '*.txt')
        documents = []
        for file_path in glob.glob(docs_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                base_name = os.path.basename(file_path)
                doc_id = base_name.replace('.txt', '')
                doc_type = doc_id.replace('_policy', '')
                documents.append(
                    Document(page_content=content, metadata={"id": doc_id, "type": doc_type})
                )
        print(f"Loaded {len(documents)} documents.")
        return documents

    def _setup_vectorstore(self):
        """Creates the FAISS vector store from the loaded documents."""
        documents = self._load_policy_documents()
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", "- ", " "],
        )
        split_docs = text_splitter.split_documents(documents)
        self.vectorstore = FAISS.from_documents(split_docs, self.embeddings)
        print("Vector store created successfully.")

    def _setup_qa_chain(self):
        """Sets up the question-answering chain with a detailed prompt."""
        if not self.vectorstore:
            raise ValueError("Vector store must be initialized before setting up the QA chain.")

        prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""You are Roo, the friendly and professional Qantas booking assistant. 
            Use the official Qantas policy information below to answer the user's question accurately.

            Official Qantas Policy Information:
            {context}

            User's Question: {question}

            Instructions:
            - Answer based *only* on the policy information provided.
            - Be concise but include key details like fees, timeframes, and conditions.
            - If you mention a fee, specify the currency (e.g., AUD, USD).
            - Maintain a helpful, welcoming tone and use an emoji where appropriate. 🦘

            Answer:"""
        )

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt": prompt_template},
            return_source_documents=True,
        )
        print("QA chain is ready.")

    def _initialize_rag(self):
        """A single private method to orchestrate the RAG system setup."""
        print("Initializing RAG system...")
        self._setup_vectorstore()
        self._setup_qa_chain()
        print("✅ RAG system initialization complete.")

    def answer_question(self, question: str) -> str:
        """The public method to answer a question using the RAG chain."""
        if not self.qa_chain:
            return "Apologies, my knowledge base is currently unavailable. Please try again shortly."
        try:
            result = self.qa_chain.invoke({"query": question})
            return result["result"]
        except Exception as e:
            print(f"Error during QA chain invocation: {e}")
            return "I apologize, but I encountered an issue while retrieving that information. Could you ask in a different way?"

# create one instance for the entire app
rag_system = QantasPolicyRAG()