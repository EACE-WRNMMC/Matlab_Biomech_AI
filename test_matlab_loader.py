from matlab_loader import load_matlab_repository


repo = "/home/sparky/MatlabRepo/Raw"


documents = load_matlab_repository(repo)


print(
    f"Found {len(documents)} MATLAB functions"
)


for doc in documents[:5]:
    print("----------------")
    print(doc.metadata)
