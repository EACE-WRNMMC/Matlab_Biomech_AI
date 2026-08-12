from llama_index.core import VectorStoreIndex, Document, Settings
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama


# Embedding model
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434"
)

# LLM
Settings.llm = Ollama(
    model="qwen-matlab",
    base_url="http://localhost:11434",
    request_timeout=120
)


# Fake MATLAB knowledge for testing
documents = [
    Document(
        text="""
Function:
quatNormalize(q)

File:
math/quaternion/quatNormalize.m

Purpose:
Normalizes a quaternion so that its magnitude is one.

MATLAB:
function qn = quatNormalize(q)
    qn = q / norm(q);
end
"""
    ),

    Document(
        text="""
Function:
imuPredict(x,u)

File:
navigation/imuPredict.m

Purpose:
Propagates inertial navigation state using IMU measurements.

MATLAB:
function xnew = imuPredict(x,u)
    xnew = x + u;
end
"""
    )
]


index = VectorStoreIndex.from_documents(documents)

query_engine = index.as_query_engine()

response = query_engine.query(
    """
    I need to normalize a quaternion.
    Where is the relevant MATLAB function?
    """
)

print(response)
