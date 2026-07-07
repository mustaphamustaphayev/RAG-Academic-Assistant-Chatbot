from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document  

def main():
    file_path = r"C:\Users\ASUS\Desktop\brain\mock_bhos_az.txt"
    with open(file_path, encoding='utf-8') as f:
        lines = f.readlines()
    
    seen = set()
    clean_lines = []
    for line in lines:
        cleaned = line.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            clean_lines.append(line)

    print(f"Original line count: {len(lines)} -> Cleaned line count: {len(clean_lines)}")

    source_data = {}
    current_source = "https://bhos.edu.az" 

    for line in clean_lines:
        line = line.strip()
        if line.startswith("--- SOURCE:"):
            current_source = line.replace("--- SOURCE:", "").replace("---", "").strip()
        elif line:
            if current_source not in source_data:
                source_data[current_source] = []
            source_data[current_source].append(line)

    print("The data is divided into parts...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)
    
    chunks = []
    for source, lines in source_data.items():
        full_text = "\n".join(lines)
        split_texts = text_splitter.split_text(full_text)
        
        for text in split_texts:
            doc = Document(
                page_content=f"passage: {text}", 
                metadata={"source": source}
            )
            chunks.append(doc)
        
    print(f"Number of resulting final pieces: {len(chunks)}")

    model_name = 'intfloat/multilingual-e5-base'
    embeddings = HuggingFaceEmbeddings(model_name=model_name)

    print("Vectors are calculated and written to the ChromaDB database...")
    persist_dir = "./bhos_vector_db"

    vector_db = Chroma.from_documents(
        documents = chunks,
        embedding = embeddings,
        persist_directory = persist_dir
    )
    print("🎉The vector database was successfully updated, and the links were saved!")

if __name__ == '__main__':
    main()