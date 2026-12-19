//2a insertOne - demonstrates data types
db.products.insertOne({
    title: "The Legend of Zelda: Tears of the Kingdom",
    platform: "Nintendo Switch",
    genre: "Adventure",
    product_type: "Game",
    condition:"New",
    price: NumberDecimal("59.99"),
    quantity: NumberInt(8),
    description: "Open-world adventure set in Hyrule.",
    created_at: new Date()
})

//2b insertMany
db.products.insertMany([
  { title: "Mario Kart 8 Deluxe", platform: "Nintendo Switch", genre: "Racing", product_type: "Game", condition: "New", price: NumberDecimal("49.99"), quantity: NumberInt(12), description: "Kart racing for up to 4 players.", created_at: new Date() },
  { title: "Minecraft", platform: "Nintendo Switch", genre: "Sandbox", product_type: "Game", condition: "New", price: NumberDecimal("29.99"), quantity: NumberInt(15), description: "Build and explore.", created_at: new Date() },
  { title: "Super Mario Bros. Wonder", platform: "Nintendo Switch", genre: "Platformer", product_type: "Game", condition: "Pre-owned", price: NumberDecimal("34.99"), quantity: NumberInt(0), description: "Pre-owned, disc in good condition.", created_at: new Date() },
  { title: "Elden Ring", platform: "PS5", genre: "RPG", product_type: "Game", condition: "New", price: NumberDecimal("49.99"), quantity: NumberInt(5), description: "Action RPG.", created_at: new Date() },
  { title: "Elden Ring", platform: "PS5", genre: "RPG", product_type: "Game", condition: "Pre-owned", price: NumberDecimal("29.99"), quantity: NumberInt(2), description: "Pre-owned copy.", created_at: new Date() },
  { title: "Marvel's Spider-Man 2", platform: "PS5", genre: "Action", product_type: "Game", condition: "New", price: NumberDecimal("69.99"), quantity: NumberInt(6), description: "Open-world action.", created_at: new Date() },
  { title: "Gran Turismo 7", platform: "PS5", genre: "Racing", product_type: "Game", condition: "Pre-owned", price: NumberDecimal("24.99"), quantity: NumberInt(1), description: "Pre-owned copy.", created_at: new Date() },
  { title: "EA Sports FC 25", platform: "PS5", genre: "Sports", product_type: "Game", condition: "New", price: NumberDecimal("59.99"), quantity: NumberInt(0), description: "Football simulation.", created_at: new Date() },
  { title: "Final Fantasy VII Rebirth", platform: "PS5", genre: "RPG", product_type: "Game", condition: "New", price: NumberDecimal("69.99"), quantity: NumberInt(4), description: "Story-driven RPG.", created_at: new Date() },
  { title: "PlayStation 5 Slim Console", platform: "PS5", genre: "Hardware", product_type: "Console", condition: "New", price: NumberDecimal("499.99"), quantity: NumberInt(3), description: "1TB console with disc drive.", created_at: new Date() },
  { title: "DualSense Wireless Controller", platform: "PS5", genre: "Hardware", product_type: "Accessory", condition: "New", price: NumberDecimal("69.99"), quantity: NumberInt(10), description: "Official PS5 controller.", created_at: new Date() },
  { title: "Halo Infinite", platform: "Xbox Series X", genre: "Shooter", product_type: "Game", condition: "Pre-owned", price: NumberDecimal("14.99"), quantity: NumberInt(3), description: "Pre-owned copy.", created_at: new Date() },
  { title: "Forza Horizon 5", platform: "Xbox Series X", genre: "Racing", product_type: "Game", condition: "New", price: NumberDecimal("39.99"), quantity: NumberInt(4), description: "Open-world racing.", created_at: new Date() },
  { title: "Starfield", platform: "Xbox Series X", genre: "RPG", product_type: "Game", condition: "New", price: NumberDecimal("49.99"), quantity: NumberInt(7), description: "Space RPG.", created_at: new Date() },
  { title: "Xbox Wireless Controller", platform: "Xbox Series X", genre: "Hardware", product_type: "Accessory", condition: "New", price: NumberDecimal("59.99"), quantity: NumberInt(2), description: "Official Xbox controller.", created_at: new Date() }
])

db.products.countDocuments()

//2c users
db.auth_user.insertMany([
    {username: "staff_ali", email: "ali@example.com", first_name: "Ali", is_staff: true, is_active: true, date_joined: new Date()},
    {username: "sara", email: "sara@example.com", first_name: "Sara", is_staff: false, is_active: true, date_joined: new Date()},
    {username: "omar", email: "omar@example.com", first_name: "Omar", is_staff: false, is_active: true, date_joined: new Date()},
])

//2d Orders - references user and product and embeds items, delivery and payment
//var lines need to be reran when reconnecting
var sara = db.auth_user.findOne({username: "sara"})
var omar = db.auth_user.findOne({username: "omar"})
var zelda = db.products.findOne({title: /Tears of the Kingdom/})
var mk = db.products.findOne({title: "Mario Kart 8 Deluxe"})
var eldenU = db.products.findOne({title: "Elden Ring", condition: "Pre-owned"})
var ds = db.products.findOne({title: "DualSense Wireless Controller"})
var spidey = db.products.findOne({title: "Marvel's Spider-Man 2"})

db.orders.insertMany([
    {
    user_id: sara._id,
    items: [
      { product_id: zelda._id, title: zelda.title, platform: zelda.platform, unit_price: zelda.price, quantity: NumberInt(1) },
      { product_id: mk._id,    title: mk.title,    platform: mk.platform,    unit_price: mk.price,    quantity: NumberInt(2) }
    ],
    total: NumberDecimal("159.97"),
    status: "Pending",
    delivery: { full_name: "Sara Ahmed", address: "Building 12, Road 45, Block 301", city: "Manama", phone: "33000001", preferred_date: ISODate("2026-12-20") },
    payment:  { status: "Paid", method: "Card", card_last4: "4242", paid_at: new Date() },
    created_at: new Date()
  },
  {
    user_id: sara._id,
    items: [
      { product_id: eldenU._id, title: eldenU.title, platform: eldenU.platform, unit_price: eldenU.price, quantity: NumberInt(1) }
    ],
    total: NumberDecimal("29.99"),
    status: "Delivered",
    delivery: { full_name: "Sara Ahmed", address: "Building 12, Road 45, Block 301", city: "Manama", phone: "33000001", preferred_date: ISODate("2026-11-15") },
    payment:  { status: "Paid", method: "Card", card_last4: "4242", paid_at: ISODate("2026-11-12T10:00:00Z") },
    created_at: ISODate("2026-11-12T10:00:00Z")
  },
  {
    user_id: omar._id,
    items: [
      { product_id: ds._id,     title: ds.title,     platform: ds.platform,     unit_price: ds.price,     quantity: NumberInt(1) },
      { product_id: spidey._id, title: spidey.title, platform: spidey.platform, unit_price: spidey.price, quantity: NumberInt(1) }
    ],
    total: NumberDecimal("139.98"),
    status: "Shipped",
    delivery: { full_name: "Omar Khalid", address: "Villa 8, Road 12, Block 905", city: "Riffa", phone: "33000002", preferred_date: ISODate("2026-12-10") },
    payment:  { status: "Paid", method: "Card", card_last4: "1881", paid_at: ISODate("2026-12-01T15:30:00Z") },
    created_at: ISODate("2026-12-01T15:30:00Z")
  }
])


//2e trade-in requests - references customer
db.tradeins.insertMany([
  { user_id: sara._id, title: "The Last of Us Part II", platform: "PS4", condition: "Good", notes: "Disc and case, no manual.", status: "Submitted", offer_value: null, staff_comment: "", submitted_at: new Date(), reviewed_at: null },
  { user_id: omar._id, title: "Halo 5: Guardians", platform: "Xbox One", condition: "Fair", notes: "Light scratches on disc.", status: "Submitted", offer_value: null, staff_comment: "", submitted_at: new Date(), reviewed_at: null },
  { user_id: omar._id, title: "Animal Crossing: New Horizons", platform: "Nintendo Switch", condition: "Like New", notes: "", status: "Approved", offer_value: NumberDecimal("20.00"), staff_comment: "Excellent condition.", submitted_at: ISODate("2026-11-28T09:00:00Z"), reviewed_at: ISODate("2026-11-29T11:00:00Z") },
  { user_id: sara._id, title: "FIFA 19", platform: "PS4", condition: "Poor", notes: "Case is cracked.", status: "Rejected", offer_value: null, staff_comment: "Outdated title with no resale demand.", submitted_at: ISODate("2026-11-20T09:00:00Z"), reviewed_at: ISODate("2026-11-21T10:00:00Z") }
])