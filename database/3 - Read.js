//3a all products
db.products.find()

//3b equality match
db.products.find({platform: "PS5"})

//3c equality on two fields
db.products.find({platform: "PS5", condition: "Pre-owned"})

//3d field selection
db.products.find({product_type: "Game"}, {title: 1, price: 1, _id: 0})

//3e comparison operator - low-stock
db.products.find({ quantity: {$lt: 3}}, {title: 1, condition: 1, quantity: 1, _id:0})

//3f sort and limit
db.products.find({}, {title: 1, price: 1, _id: 0}).sort({price: -1 }).limit(3)

//3g case insensitive search
db.products.find({title: {$regex: "mario", $options: "i"}}, {title: 1, platform: 1, _id: 0})

//3h query inside an embedded document and an embedded array
db.orders.find({"delivery.city": "Manama"}, {status: 1, total: 1, "delivery.city": 1})
db.orders.find({"items.title": "Mario Kart 8 Deluxe"}, {status: 1, items: 1})

//3i query by reference
db.orders.find({user_id: sara._id}, {status: 1, total: 1, created_at: 1})

//3j join referenced user with $lookup
db.orders.aggregate([
    {$lookup: {from: "auth_user", localField: "user_id", foreignField:"_id", as: "customer"}},
    {$project: {_id: 0, status: 1, total: 1, "customer.username": 1}}
])

//3k pending trade-ins for staff to review
db.tradeins.find({status: "Submitted"}, {title: 1, platform: 1, condition: 1, _id: 0})