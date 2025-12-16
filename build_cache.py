
import pandas as pd, json, os, sys
from wordcloud import WordCloud, STOPWORDS as WC_STOPWORDS
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

STOPWORDS = set(list(WC_STOPWORDS) + ["the","is","and","to","of","in","a","for","on","with","this","that","it","as","are","was","but","be","by","or","from","at","an","if","you","your","i","we","they","their","our","us","has","have","had"])

def safe_filename(name):
    return "".join(c if c.isalnum() or c in ('_','-') else '_' for c in str(name))[:100]

def build_wordcloud_image(text_series, out_path, max_words=120, width=1400, height=700):
    text = " ".join(text_series.fillna("").astype(str).tolist())
    wc = WordCloud(width=width, height=height, stopwords=STOPWORDS, background_color='white', max_words=max_words)
    wc.generate(text if text.strip() else "empty")
    wc.to_file(out_path)

def analyze_subreddit(df_sub):
    posts = int(len(df_sub))
    avg_score = round(float(df_sub['score'].mean()) if posts else 0,2)
    avg_comments = round(float(df_sub['num_comments'].mean()) if posts else 0,2)
    analyzer = SentimentIntensityAnalyzer()
    text = df_sub[['title','selftext']].fillna('').agg(' '.join, axis=1)
    labels = text.apply(lambda t: 'positive' if analyzer.polarity_scores(t)['compound']>=0.05 else ('negative' if analyzer.polarity_scores(t)['compound']<=-0.05 else 'neutral'))
    sentiment = labels.value_counts().to_dict()
    hourly = [{'posts': int(df_sub[df_sub['hour']==h].shape[0])} for h in range(24)]
    top_posts = df_sub.sort_values('score', ascending=False).head(10)[['title','score','num_comments','url']].to_dict('records')
    return {'posts':posts,'avg_score':avg_score,'avg_comments':avg_comments,'sentiment':sentiment,'hourly':hourly,'top_posts':top_posts}

def run():
    df = pd.read_csv('data/reddit_data.csv')
    df['created_iso'] = pd.to_datetime(df['created_iso'], errors='coerce')
    df['hour'] = df['created_iso'].dt.hour.fillna(0).astype(int)
    os.makedirs('static/wordclouds', exist_ok=True)

    analyzer = SentimentIntensityAnalyzer()
    text_all = df[['title','selftext']].fillna('').agg(' '.join, axis=1)
    labels_all = text_all.apply(lambda t: 'positive' if analyzer.polarity_scores(t)['compound']>=0.05 else ('negative' if analyzer.polarity_scores(t)['compound']<=-0.05 else 'neutral'))

    top = df['subreddit'].value_counts().head(15).reset_index()
    top.columns = ['subreddit','posts']

    top_by_score = df.groupby('subreddit')['score'].sum().nlargest(15).reset_index()
    top_by_score.columns = ['subreddit','total_score']

    build_wordcloud_image(text_all, 'static/wordclouds/global.png')

    per_sub = {}
    for sub in df['subreddit'].unique():
        d = df[df['subreddit']==sub]
        img = f"static/wordclouds/{safe_filename(sub)}.png"
        build_wordcloud_image(d[['title','selftext']].fillna('').agg(' '.join, axis=1), img, max_words=80, width=1000, height=500)
        per_sub[sub] = {
            'metrics': analyze_subreddit(d),
            'wordcloud_image': img.replace('static/','')
        }

    cache = {
        'basic': {'total_posts':int(len(df))},
        'top_subreddits': top.to_dict('records'),
        'top_subreddits_by_score': top_by_score.to_dict('records'),
        'hourly': df.groupby('hour').size().reindex(range(24), fill_value=0).reset_index(name='posts').to_dict('records'),
        'sentiment': labels_all.value_counts().to_dict(),
        'global_wordcloud':'wordclouds/global.png',
        'per_subreddit': per_sub,
        'all_subreddits': sorted(df['subreddit'].unique().tolist())
    }

    with open('data/analytics_cache.json','w') as f:
        json.dump(cache,f,indent=2)

    print('Cache built')

if __name__ == '__main__':
    run()
