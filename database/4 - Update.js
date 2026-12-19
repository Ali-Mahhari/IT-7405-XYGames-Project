//4a updateone
db.products.updateOne(
    {title: "Forza Horizon 5"},
    {$set: {price: NumberDecimal("34.99")}}
)

//4b updateOne with $inc - customer buys last pre-owned gran turismo 7
db.products.updateOne(
    {title: "Gran Turismo 7", condition: "Pre-owned"},
    {$inc: {quantity: -1}}
)

//4c updateOne - staff advancing order stage
db.orders.updateOne(
    {user_id: omar._id, status: "Shipped"},
    {$set: {status: "Delivered"}}
)

//4d updateOne - staff approve a trade-in request with an offer
db.tradeins.updateOne(
    {title: "The Last of Us Part II", status: "Submitted"},
    {$set: {status: "Approved", offer_value: NumberDecimal("15.00"), staff_comment:"Good condition, accepted.", reviewed_at: new Date()}}
)

//4e updateOne + insertOne - completing trade-in and adding game to stock
db.tradeins.updateOne(
    {title: "Animal Crossing: New Horizons", status: "Approved"},
    {$set: {status: "Completed"}}
)
db.products.insertOne({
    title: "Animal Crossing: New Horizons", platform: "Nintendo Switch", genre: "Simulation",
    product_type: "Game", condition: "Pre-owned", price: NumberDecimal("34.99"),
    quantity: NumberInt(1), description: "Pre-owned copy from trade-in.", created_at: new Date()
})

//4f updateMany - restock delivery
db.products.updateMany(
    {condition: "New", quantity: {$lt: 3}},
    {$inc: {quantity: 5}}
)

//4g updateMany - rename platform label
db.products.updateMany(
    {platform: "Xbox Series X"},
    {$set: {platform: "Xbox Series X|S"}}
)

//4h replaceOne - replace faulty document
db.products.replaceOne(
    {title: "Halo Infinite"},
    {title: "Halo Infinite", platform: "Xbox Series X|S", genre: "Shooter", product_type: "Game",
        condition: "Pre-owned", price: NumberDecimal("17.99"), quantity: NumberInt(3),
        description: "Pre-owned copy, case and disc included.", created_at: new Date()}
)
db.products.findOne({title: "Halo Infinite"})