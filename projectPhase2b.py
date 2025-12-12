# -*- coding: utf-8 -*-
"""
Created on Thu Nov 20 19:49:29 2025

@author: smsch
"""

import random
import time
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
    
#########################################################
### Phase 2

def randomPrediction(u,m):
    return random.uniform(1,5)

def meanUserRatingPrediction(u, m, rLu):
    userRatings=rLu[u-1]
    ratings=[]
    for i in userRatings.values():
        ratings.append(i)
    
    return sum(ratings)/len(ratings)

def meanMovieRatingPrediction(u, m, rLm):
    movieRatings = rLm[m-1]
    ratings=[]
    for i in movieRatings.values():
        ratings.append(i)
    if ratings == []:
        return None
    return sum(ratings)/len(ratings)

def demRatingPrediction(u, m, userList, rLu):
    age = userList[u-1]["age"]
    ratings = []
    for i in range(len(userList)):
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
    testPercent = testPercent/100
    testingIndex = int(len(rawRatings) * testPercent)
    shuffledRatings= random.sample(rawRatings, k=len(rawRatings))
    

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

### Helper Functions

userList = createUserList()
numUsers = len(userList)
movieList = createMovieList()
numMovies = len(movieList)
rawRatings = readRatings()
[rLu, rLm] = createRatingsDataStructure(numUsers, numMovies, rawRatings)


def similarity(u, v, rLu):
    uKeys = rLu[u-1].keys()
    vKeys = rLu[v-1].keys()
    uMeanRating = sum(rLu[u-1].values())/ len(rLu[u-1].values())
    vMeanRating = sum(rLu[v-1].values())/ len(rLu[v-1].values())
    numeratorSum=0
    uDenominatorSum=0
    vDenominatorSum = 0
    for key in uKeys:
        if key in vKeys:
            numerator = ((rLu[u-1][key]) - uMeanRating) * ((rLu[v-1][key]) - vMeanRating)
            uDenominator = ((rLu[u-1][key]) - uMeanRating) **2
            vDenominator = ((rLu[v-1][key]) - vMeanRating) **2
            numeratorSum += numerator
            uDenominatorSum += uDenominator
            vDenominatorSum += vDenominator
        if numeratorSum == 0 or uDenominatorSum == 0 or vDenominatorSum == 0:
            return 0
    return numeratorSum / (((uDenominatorSum)**0.5) * ((vDenominatorSum)**0.5))
            
def kNearestNeighbors(u, rLu, k):
    similarites = []
    NearestNeighbors = []
    for v in range(len(rLu)+1):
        if v != (u-1):
            similarUV = (v+1, similarity(u-1, v, rLu))
            similarites.append(similarUV)

    sortedSimilarities = sorted(similarites, key=lambda x: (-x[1], x[0]))        
    
    for i in range(0, k):
        NearestNeighbors.append(sortedSimilarities[i])

    return NearestNeighbors

def CFRatingPrediction(u, m, rLu, friends):
    uMeanRating = sum(rLu[u-1].values())/ len(rLu[u-1].values())
    numeratorSum=0
    denominatorSum=0
    for user, similarUV in friends:
        if user-1 < 0 or user-1 >= len(rLu):
            continue

        userMeanRating = sum(rLu[user-1].values())/ len(rLu[user-1].values())
        
        if (m-1) not in rLu[user-1]:
            continue
        
        numerator = (rLu[user-1][m-1] - userMeanRating) * similarUV
        numeratorSum += numerator
        denominatorSum += abs(similarUV)
        
    if denominatorSum == 0:
        return uMeanRating
    
    return uMeanRating + (numeratorSum / denominatorSum)



    


def predictionAlgorithms(rawRatings, numUsers, numMovies):
   

    trainingSet, testSet = partitionRatings(rawRatings, 20)
    trainingRLu, trainingRLm = createRatingsDataStructure(numUsers, numMovies, trainingSet)

    actuals = []
    predictions = [[] for _ in range(9)]
    
    users = max(0,len(trainingRLu)-1)

    for (u, m, actual_rating) in testSet:
        actuals.append(actual_rating)

        i = randomPrediction(u, m)
        predictions[0].append(i)


        j = meanUserRatingPrediction(u, m, trainingRLu)
        predictions[1].append(j)


        k = meanMovieRatingPrediction(u, m, trainingRLm)
        predictions[2].append(k)
        

        if userList is not None:
            l = demRatingPrediction(u, m, userList, trainingRLu)
            predictions[3].append(l)
        else:
            predictions[3].append(None)

        if movieList is not None:
            n = genreRatingPrediction(u, m, movieList, trainingRLu)
            predictions[4].append(n)
        else:
            predictions[4].append(None)


        kValues= [10,100,500, users]
       
        for i,k in enumerate(kValues):
            friends = kNearestNeighbors(u, trainingRLu, k)
            friendsPred = CFRatingPrediction(u, m, trainingRLu, friends)   
        
            predictions[5+i].append(friendsPred)
    
    
    rmseOfPredictions = []
    for prediction in predictions:
        rmseOfPred = rmse(actuals, prediction)
        rmseOfPredictions.append(rmseOfPred)

    return rmseOfPredictions

def mainProgram():

    userList = createUserList()
    numUsers = len(userList)
    movieList = createMovieList()
    numMovies = len(movieList)
    rawRatings = readRatings()
    
    

    repitions = 10
    rmseAlgos = [[] for _ in range(9)]

    for r in range(repitions):
        values = predictionAlgorithms(rawRatings, numUsers, numMovies)

        for i, val in enumerate(values):
            rmseAlgos[i].append(val)

        print(f"Run {r+1}: {[round(v, 4) for v in values]}")



    data = []
    for i in range(len(rmseAlgos)):
        vals = [float(val) for val in rmseAlgos[i] if val is not None]

        data.append(vals)

    return data

data=mainProgram()

plt.boxplot(data, patch_artist=True)
plt.title("RMSE Distribution")
plt.ylabel("RMSE")
plt.xlabel("Algorithm")
plt.xticks([1,2,3,4,5,6,7,8,9],["Random", "Mean\nUser", "Mean\nMovie", "Demographic\nMean", "Genre\nMean", "CF 10", "CF 100", "CF 500", "CF All Users"])
plt.show()



