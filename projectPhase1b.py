# 
def createUserList():
    users=[]
    with open("u.user","r") as user:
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
    
    
    with open("u.item",encoding = "ISO-8859-1") as item:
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
    with open("u.data","r") as data:
        for line in data:
            new_line=line.split()
            elements=(int(new_line[0]),int(new_line[1]),int(new_line[2]))
            ratings.append(elements)
    return ratings

def createRatingsDataStructure(numUsers, numItems, ratingTuples):
    rLu=[{} for _ in range(numUsers)]
    rLm=[{} for _ in range(numItems)]
    
    for (user, movie, rating) in ratingTuples:
        if user <= numUsers and movie <= numItems:
            rLu[user - 1][movie] = rating
            rLm[movie - 1][user] = rating
    return [rLu, rLm]

def createGenreList():
    genres = []
    with open("u.genre", "r") as genre:
        for line in genre:
            if line.strip():
                genreName = line.strip().split('|')[0]
                genres.append(genreName)
    return genres

def demGenreRatingFractions(userList, movieList, rLu, gender, ageRange, ratingRange):
    numGenres=19
    genreCounts=[0]*numGenres
    totalRatings=0

    
    r1, r2 = ratingRange
    if r1 > r2:
        return [0]*numGenres
    
    for userID, userInfo in enumerate(userList, start=1):
        if gender != "A" and userInfo["gender"] != gender:
            continue

        if not (ageRange[0] <= userInfo["age"] < ageRange[1]):
            continue


        for movie_id, rating in rLu[userID - 1].items():
            totalRatings += 1
            if r1 <= rating <= r2:
                movie_genres = movieList[movie_id - 1]["genre"]
                for i in range(numGenres):
                    genreCounts[i] += movie_genres[i]

    
    if totalRatings == 0:
        return [None] * numGenres
    return [count / totalRatings for count in genreCounts]

###Plots
userList  = createUserList()       
movieList = createMovieList()      
rawRatings = readRatings()
numUsers = len(userList)
numMovies = len(movieList)
rLu, rLm = createRatingsDataStructure(numUsers, numMovies, rawRatings)
genreList = createGenreList()

femaleHighRatings = demGenreRatingFractions(userList, movieList, rLu, "F", [0, 100], [4, 5])
maleHighRatings  = demGenreRatingFractions(userList, movieList, rLu, "M", [0, 100], [4, 5])

femaleLowRatings = demGenreRatingFractions(userList, movieList, rLu, "F", [0, 100], [1, 2])
maleLowRatings   = demGenreRatingFractions(userList, movieList, rLu, "M", [0, 100], [1, 2])


youngHighRatings = demGenreRatingFractions(userList, movieList, rLu, "A", [20, 30], [4, 5])
oldHighRatings   = demGenreRatingFractions(userList, movieList, rLu, "A", [50, 60], [4, 5])

youngLowRatings = demGenreRatingFractions(userList, movieList, rLu, "A", [20, 30], [1, 2])
oldLowRatings   = demGenreRatingFractions(userList, movieList, rLu, "A", [50, 60], [1, 2])

import matplotlib.pyplot as plt
import numpy as np

genres = ["Action", "Comedy", "Drama", "Horror", "Romance"]
genreIndex = [genreList.index(g) for g in genres]




x = np.arange(len(genres))
width = 0.35  

fig, ax = plt.subplots(layout='constrained')
ax.bar(x - width/2,[femaleHighRatings[i] for i in genreIndex] , width, label="Female", color='blue')
ax.bar(x + width/2, [maleHighRatings[i] for i in genreIndex], width, label="Male", color='hotpink')
ax.set_ylabel("Fraction of ratings")
ax.set_title("High Ratings by Gender")
ax.set_xticks(x)
ax.set_xticklabels(genres)
ax.set_ylim(0, 1)
ax.legend()
plt.show()

fig, ax = plt.subplots(layout='constrained')
ax.bar(x - width/2, [femaleLowRatings[i] for i in genreIndex], width, label="Female", color='blue') 
ax.bar(x + width/2, [maleLowRatings[i] for i in genreIndex], width, label="Male", color='hotpink')
ax.set_ylabel("Fraction of ratings")
ax.set_title("Low Ratings by Gender")
ax.set_xticks(x)
ax.set_xticklabels(genres)
ax.set_ylim(0, 1)
ax.legend()
plt.show()

fig, ax = plt.subplots(layout='constrained')
ax.bar(x - width/2, [youngHighRatings[i] for i in genreIndex], width, label="Age 20-29", color='rebeccapurple')
ax.bar(x + width/2,[oldHighRatings[i] for i in genreIndex] , width, label="Age 50-59", color='darkorange')
ax.set_ylabel("Fraction of ratings")
ax.set_title("High Ratings by Age")
ax.set_xticks(x)
ax.set_xticklabels(genres)
ax.set_ylim(0, 1)
ax.legend()
plt.show()


fig, ax = plt.subplots(layout='constrained')
ax.bar(x - width/2, [youngLowRatings[i] for i in genreIndex], width, label="Age 20-29", color='rebeccapurple')
ax.bar(x + width/2,[oldLowRatings[i] for i in genreIndex] , width, label="Age 50-59", color='darkorange')
ax.set_ylabel("Fraction of ratings")
ax.set_title("Low Ratings by Age")
ax.set_xticks(x)
ax.set_xticklabels(genres)
ax.set_ylim(0, 1)
ax.legend()
plt.show()
