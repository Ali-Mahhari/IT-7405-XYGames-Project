//Query 1 (catalogue page): customer filters by platform, ascending sort
//6a *before* the index
db.products.find({platform: "Nintendo Switch"}).sort({price: 1}).explain("executionStats")

//6b create a compound index
db.products.createIndex({platform: 1, price: 1}, {name: "platform_price"})
db.products.getIndexes()

//6c after the index
db.products.find({platform: "Nintendo Switch"}).sort({price: 1}).explain("executionStats")

//Query 2 (staff orders page): orders filtered by status and recency
db.orders.find({status: "Pending"}).sort({created_at: -1}).explain("executionStats")