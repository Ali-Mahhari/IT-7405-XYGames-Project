//5a deleteOne (ex. the store stops selling a game)
db.products.deleteOne({title: "Starfield"})

//5b deleteMany - removed sold out pre-owned listings since they cannot be consistently restocked
db.products.deleteMany({condition: "Pre-owned", quantity: 0})

db.products.countDocuments()