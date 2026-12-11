def similar_products(product, candidates):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    if not candidates:
        return []

    products = [product, *candidates]
    texts = [f'{item.category.name} {item.name} {item.description}' for item in products]
    vectors = TfidfVectorizer(
        ngram_range=(1, 2), stop_words='english', strip_accents='unicode',
    ).fit_transform(texts)
    scores = cosine_similarity(vectors[0], vectors[1:]).ravel()
    ranked = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)
    return [item for item, score in ranked if score > 0][:4]
