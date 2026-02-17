from langchain_text_splitters import RecursiveCharacterTextSplitter


def semantic_chunk_text(text: str, chunk_size: int = 800, chunk_overlap: int = 120):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",  # paragraphs
            "\n",  # lines
            ". ",  # sentences
            " ",  # words
            ""  # fallback
        ],
    )

    return splitter.split_text(text)
