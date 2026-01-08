// MongoDB Implementation: Basic Operations
// Operation 1: Load Data
// Import the provided JSON file into collection 'products'

const { MongoClient } = require('mongodb');
const fs = require('fs');

async function loadData() {
    const uri = 'mongodb://localhost:27017'; // Update if needed
    const dbName = 'fleximart';
    const client = new MongoClient(uri);
    try {
        await client.connect();
        const db = client.db(dbName);
        const productsCollection = db.collection('products');
        // Read JSON file
        const data = JSON.parse(fs.readFileSync('./part2-nosql/products_catalog.json', 'utf8'));
        // Insert data into 'products' collection
        const result = await productsCollection.insertMany(Array.isArray(data) ? data : [data]);
        console.log(`Inserted ${result.insertedCount} documents into 'products' collection.`);
    } catch (err) {
        console.error('Error loading data:', err);
    } finally {
        await client.close();
    }
}

// Operation 2: Query for Electronics products with price < 50000, returning name, price, stock.

async function queryElectronics() {
    const uri = 'mongodb://localhost:27017';
    const dbName = 'fleximart';
    const client = new MongoClient(uri);
    try {
        await client.connect();
        const db = client.db(dbName);
        const productsCollection = db.collection('products');
        const results = await productsCollection.find(
            { category: "Electronics", price: { $lt: 50000 } },
            { projection: { name: 1, price: 1, stock: 1, _id: 0 } }
        ).toArray();
        console.log("Electronics products with price < 50000:", results);
    } catch (err) {
        console.error('Error querying data:', err);
    } finally {
        await client.close();
    }
}

// Operation 3: Review Analysis
// Find all products that have average rating >= 4.0
// Use aggregation to calculate average from reviews array

async function reviewAnalysis() {
    const uri = 'mongodb://localhost:27017';
    const dbName = 'fleximart';
    const client = new MongoClient(uri);
    try {
        await client.connect();
        const db = client.db(dbName);
        const productsCollection = db.collection('products');
        const results = await productsCollection.aggregate([
            { $match: { reviews: { $exists: true, $ne: [] } } },
            { $addFields: {
                avg_rating: { $avg: "$reviews.rating" }
            }},
            { $match: { avg_rating: { $gte: 4.0 } } },
            { $project: { name: 1, avg_rating: 1, reviews: 1, _id: 0 } }
        ]).toArray();
        console.log("Products with average rating >= 4.0:", results);
    } catch (err) {
        console.error('Error in review analysis:', err);
    } finally {
        await client.close();
    }
}

// Run Operation 1
loadData();

// Run Operation 2
// queryElectronics();

// Run Operation 3
// reviewAnalysis();
