import requests
url="http://localhost:11434/api/chat"
payload={
    "model":"qwen2.5-coder:3b",
    "messages":[
        {
        "role":"user",
        "content":"Explain embeddings using a simple analogy."
        }
    ],
    #"stream":True
    "stream":False
}
response=requests.post(url,json=payload)
print("Status:",response.status_code)
print("Content-Type:",response.headers.get("Content-Type"))
#print("Raw response:")
print(response.text)
print("================================")
result=response.json()
print(result["message"]["content"])