

import random
import matplotlib.pyplot as plt

def createUserList():
    users=[]
    with open("ml-100k/u.user","r") as user:
        for line in user:
            user=line.strip().split("|")
        
            age = int(user[1])
            gender = user[2]
            occupation = user[3]
            zipcode = user[4]
            userDemos={"age":age,"gender":gender,"occupation":occupation,"zip":zipcode}
            users.append(userDemos)
    return users

def createMovieList():
    movies=[]
    
    
    with open("ml-100k/u.item",encoding = "ISO-8859-1") as item:
        for line in item:
            movie=line.strip().split("|")
    
            title=movie[1]
            release=movie[2]
            videorelease=movie[3]
            url=movie[4]
        
            genre = [int(i) for i in movie[5:]]
            
            movieParts={"title":title,"release date":release, "video release date":videorelease, "IMDB url":url,"genre":genre}
            movies.append(movieParts)
    
    return movies

def readRatings():
    ratings=[]
    with open("ml-100k/u.data","r") as data:
        for line in data:
            new_line=line.split()
            elements=(int(new_line[0]),int(new_line[1]),int(new_line[2]))
            ratings.append(elements)
    return ratings

def createRatingsDataStructure(numUsers, numItems, ratingTuples):
    ratingsList1 = []
    ratingsList2 = []
    
    for i in range(numUsers):
        ratingsList1.append({})
        
    for i in range(numItems):
        ratingsList2.append({})
        
    for rating in ratingTuples:
        ratingsList1[rating[0]-1][rating[1]]=rating[2]
        ratingsList2[rating[1]-1][rating[0]] = rating[2]
        
    return [ratingsList1, ratingsList2]

def createGenreList():
    genres = []
    with open("ml-100k/u.genre", "r") as genre:
        for line in genre:
            if line.strip():
                genreName = line.strip().split('|')[0]
                genres.append(genreName)
    return genres

def demGenreRatingFractions(userList, movieList, rLu, gender, ageRange, ratingRange):
    numGenres = len(movieList[0]["genre"])
    numerator = [0]*numGenres
    denominator = 0
    
    for i in range(len(userList)):
        if ((gender == "A") or (userList[i]["gender"] == gender)) and (ageRange[0] <= userList[i]["age"] < ageRange[1]):
            denominator = denominator + len(rLu[i])
            
            for movie in rLu[i]:
                rating = rLu[i][movie]
                
                if (ratingRange[0] <= rating <= ratingRange[1]):
                    j=0
                    for bit in movieList[movie-1]["genre"]:
                        numerator[j] = numerator[j] + bit
                        j = j + 1
                       
    return [numerator[i]/denominator if denominator > 0 else None for i in range(len(numerator))]

    ### Helper Functions

userList = createUserList()
numUsers = len(userList)
movieList = createMovieList()
numMovies = len(movieList)
rawRatings = readRatings()
[rLu, rLm] = createRatingsDataStructure(numUsers, numMovies, rawRatings)   
#########################################################
### Phase 2

def randomPrediction(u,m):
    return random.uniform(1,5)

def meanUserRatingPrediction(u, m, rLu):
    userRatings=rLu[u-1].values()
    if len(userRatings)==0:
        return None
    
    return sum(userRatings)/len(userRatings)

def meanMovieRatingPrediction(u, m, rLm):
    movieRatings = rLm[m-1].values()
    if len(movieRatings) == 0:
        return None
    return sum(movieRatings)/len(movieRatings)

def demRatingPrediction(u, m, userList, rLu):
    if rLu is None:
        return None
    age = userList[u-1]["age"]
    ratings = []
    for i in range(len(userList)):
        if i==u-1:
            continue
        if m in rLu[i].keys() and i != (u-1):
            if ((userList[i]["gender"] == userList[u-1]["gender"]) and (userList[i]["age"] in range(age-5, age+6))):
                rating = rLu[i][m]
                ratings.append(rating)
    
    if ratings == []:
        return None

    return sum(ratings)/len(ratings) 

def genreRatingPrediction(u, m, movieList, rLu):
    genre = movieList[m-1]["genre"]
    movies = []
    ratings = []
    genreIndex = []
    
    for i in range(len(genre)):
        if genre[i] == 1:
            genreIndex.append(i)

    for movie in range(len(movieList)):
        for j in genreIndex:
            if (movieList[movie]["genre"][j] == 1) and (movie not in movies):
                movies.append(movie)
            
    for k in movies:
        ID = k + 1
        if ID == m:
            continue
        
        if ID in rLu[u-1].keys():
            ratings.append(rLu[u-1][ID])
        
    if len(ratings) == 0:
        return None
    
    return sum(ratings)/len(ratings)
    
def partitionRatings(rawRatings, testPercent):
    
    shuffledRatings = rawRatings[:]
    random.shuffle(shuffledRatings)
    
    testingIndex = int(len(shuffledRatings) * (testPercent/100))

    testSet=shuffledRatings[:testingIndex]
    trainingSet=shuffledRatings[testingIndex:]

    return [trainingSet, testSet]

def rmse(actualRatings, predictedRatings):
    T = 0
    difference = 0
    
    for i, j in zip(actualRatings, predictedRatings):
        if i is None or j is None:
            continue
        difference += (i - j)**2
        T += 1
        
    return (difference / T)**0.5



#### Phase 3

def similarity(u, v, rLu):
    uRatings=rLu[u-1]
    vRatings=rLu[v-1]
    movies=[]
    
    numeratorSum=0
    uDenominatorSum=0
    vDenominatorSum = 0
    
    for key in uRatings.keys():
        if key in vRatings.keys():
            movies.append(key)
        else:
            None
    if len(movies)==0:
        return 0    
    
    uMeanRating= sum(uRatings.values()) / len(uRatings)
    vMeanRating = sum(vRatings.values()) / len(vRatings)

    for movie in movies:
        numerator =  (uRatings[movie] - uMeanRating) * (vRatings[movie] - vMeanRating)
        uDenominator = ((uRatings[movie]) - uMeanRating) **2
        vDenominator = ((vRatings[movie]) - vMeanRating) **2
        
        numeratorSum += numerator
        uDenominatorSum += uDenominator
        vDenominatorSum += vDenominator
        
    if uDenominatorSum == 0 or vDenominatorSum == 0:
        return 0
    
    return numeratorSum / ((uDenominatorSum**0.5) * (vDenominatorSum**0.5))           

def kNearestNeighbors(u, rLu, k):
    similarites = []
    
    for v in range(1,len(rLu)+1):
        if v != (u):
            similarites.append((v , similarity(u, v, rLu)))

    sortedSimilarities = sorted(similarites, key=lambda x: (-x[1], x[0]))        

    return sortedSimilarities[:k]

def CFRatingPrediction(u, m, rLu, friends):
    uRatings=rLu[u-1]
    if len(uRatings) == 0:
        return None
    uMeanRating = sum(uRatings.values())/ len(uRatings)
    numeratorSum=0
    denominatorSum=0
    for user, similarUV in friends:
        userRatings=rLu[user-1]
    
        if m in userRatings:
            userMeanRating = sum(userRatings.values())/ len(userRatings)
            numeratorSum += (userRatings[m] - userMeanRating) * similarUV
            denominatorSum += abs(similarUV)

    if denominatorSum == 0:
        return None
    
    return uMeanRating + (numeratorSum / denominatorSum)

def SimilarityMatrix(rLu):
    n = len(rLu)
    UV=[[0]*n for _ in range(n)]

    for u in range(1, n+1):
        for v in range(u, n+1):
            if u == v:
                sim = 1.0
            else:
                sim = similarity(u, v, rLu)
            UV[u-1][v-1] = sim
            UV[u-1][v-1] = sim

    return UV

def kNearestNeighborsMatrix(u, UVmatrix, k):
    uID = u-1
    sims = []
    
    for vID in range(len(UVmatrix)):
        if vID == uID:
            continue
        sims.append((vID+1, UVmatrix[uID][vID]))
    sims.sort(key=lambda x: (-x[1], x[0]))
    return sims[:k]



def mainProgram():
    userList = createUserList()
    moviesList = createMovieList()
    rawRatings = readRatings()

    numUsers = len(userList)
    numMovies = len(moviesList)
    
    results = {"Random": [], "User Mean": [], 
               "Movie Mean": [], "Demographic Mean": [], 
               "Genre Mean": [], "CF, k=10": [], 
               "CF, k=100": [], "CF, k=500": [], 
               "CF, k=All Users":[]}
    kValues= [10,100,500, None]
    
    for rep in range(1,10):
        trainingSet, testSet = partitionRatings(rawRatings, 20)
        trainingRLu, trainingRLm = createRatingsDataStructure(numUsers, numMovies, trainingSet)
        
        sim = SimilarityMatrix(trainingRLu)
        
        actual = []
        random = []
        user = []
        movie = []
        demo = []
        genre = []
        cf_10 = []
        cf_100 = []
        cf_500 = []
        cf_all = []
     
        for (u, m, rating) in testSet:
            actual.append(rating)
            
            random.append(randomPrediction(u, m))
            user.append(meanUserRatingPrediction(u, m, trainingRLu))
            movie.append(meanMovieRatingPrediction(u, m, trainingRLm))
            demo.append(demRatingPrediction(u, m, userList, trainingRLu))
            genre.append(genreRatingPrediction(u, m, movieList, trainingRLu))
            
            allNeighbors = kNearestNeighborsMatrix(u, sim, numUsers)
            
            friends_10= allNeighbors[:10]
            cf_10.append(CFRatingPrediction(u, m, trainingRLu, friends_10))
            
            friends_100= allNeighbors[:100]
            cf_100.append(CFRatingPrediction(u, m, trainingRLu, friends_100))
            
            friends_500= allNeighbors[:500]
            cf_500.append(CFRatingPrediction(u, m, trainingRLu, friends_500))
            
            friendsAll = allNeighbors
            cf_all.append(CFRatingPrediction(u, m, trainingRLu, friendsAll))
        
        results["Random"].append(rmse(actual, random))
        results["User Mean"].append(rmse(actual, user))
        results["Movie Mean"].append(rmse(actual, movie))
        results["Demographic Mean"].append(rmse(actual, demo))
        results["Genre Mean"].append(rmse(actual, genre))
        results["CF, k=10"].append(rmse(actual, cf_10))
        results["CF, k=100"].append(rmse(actual, cf_100))
        results["CF, k=500"].append(rmse(actual, cf_500))
        results["CF, k=All Users"].append(rmse(actual, cf_all)) 
        
        labels=["Random", "User Mean", "Movie Mean", "Demographic Mean", "Genre Mean", "CF, k=10", "CF, k=100", "CF, k=500", "CF, k=All Users"]
        
        data=[results[name] for name in labels]
    
    
        plt.figure(figsize=(14,9))
        plt.boxplot(data, patch_artist=True)
        plt.title("RMSE Comparison of 9 Rating Prediction Algorithms")
        plt.xticks(range(1,10), labels, rotation=30, fontsize=10)
        plt.tight_layout()
        plt.ylabel("RMSE")
        plt.savefig("projectPhase3Plot.pdf")
        
if __name__ == "__main__":
    mainProgram()


