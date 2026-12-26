import math 
car = [0.90, 0.10]
automobile = [0.85, 0.15]
banana = [0.10, 0.90]
bike = [0.80, 0.20] 
apple = [0.15, 0.85]


def dot(a , b):
    total = 0 ;
    for i in range(len(a)):
        total += a[i] * b[i]
    return total

def magnitude(a):
    total = 0 ;
    for i in range(len(a)):
        total += a[i] * a[i]
    return math.sqrt(total) 

def cosine_similarity(a, b):
    return dot(a, b) / (magnitude(a) * magnitude(b))

print("car vs automobile:", cosine_similarity(car, automobile))
print("car vs banana:", cosine_similarity(car, banana))
print("car vs bike:", cosine_similarity(car, bike))
print("car vs apple:", cosine_similarity(car, apple))   