"""
Reddit API Client — No API Key Required
Fetch posts, comments, and subreddit data using Reddit's public JSON endpoints.
"""

import urllib.request
import json
import time
import ssl


class RedditClient:
    """Simple Reddit API client using public JSON endpoints."""
    
    BASE_URL = "https://www.reddit.com"
    
    def __init__(self, user_agent="PythonRedditClient/1.0"):
        self.user_agent = user_agent
        self._ctx = ssl.create_default_context()
    
    def _get(self, url):
        """Make a GET request to Reddit's JSON API."""
        req = urllib.request.Request(
            url,
            headers={"User-Agent": self.user_agent}
        )
        resp = urllib.request.urlopen(req, context=self._ctx)
        return json.loads(resp.read())
    
    def get_subreddit_posts(self, subreddit, sort="hot", limit=25, time_filter="week"):
        """Get posts from a subreddit.
        
        Args:
            subreddit: Subreddit name (without r/)
            sort: hot, new, top, rising
            limit: Number of posts (max 100)
            time_filter: hour, day, week, month, year, all (for sort=top)
        """
        url = f"{self.BASE_URL}/r/{subreddit}/{sort}.json?limit={limit}&t={time_filter}"
        data = self._get(url)
        posts = []
        for child in data["data"]["children"]:
            post = child["data"]
            posts.append({
                "id": post["id"],
                "title": post["title"],
                "author": post["author"],
                "score": post["score"],
                "upvote_ratio": post["upvote_ratio"],
                "num_comments": post["num_comments"],
                "created_utc": post["created_utc"],
                "url": post["url"],
                "selftext": post.get("selftext", ""),
                "subreddit": post["subreddit"],
                "permalink": f"https://reddit.com{post['permalink']}",
                "is_nsfw": post["over_18"],
                "flair": post.get("link_flair_text"),
            })
        return posts
    
    def search(self, query, subreddit=None, sort="relevance", limit=25):
        """Search Reddit posts.
        
        Args:
            query: Search query
            subreddit: Optional subreddit to search within
            sort: relevance, hot, top, new, comments
            limit: Number of results
        """
        if subreddit:
            url = f"{self.BASE_URL}/r/{subreddit}/search.json?q={query}&restrict_sr=on&sort={sort}&limit={limit}"
        else:
            url = f"{self.BASE_URL}/search.json?q={query}&sort={sort}&limit={limit}"
        
        data = self._get(url)
        return [
            {
                "title": child["data"]["title"],
                "author": child["data"]["author"],
                "score": child["data"]["score"],
                "subreddit": child["data"]["subreddit"],
                "permalink": f"https://reddit.com{child['data']['permalink']}",
                "num_comments": child["data"]["num_comments"],
            }
            for child in data["data"]["children"]
        ]
    
    def get_comments(self, subreddit, post_id, limit=50):
        """Get comments from a post.
        
        Args:
            subreddit: Subreddit name
            post_id: Post ID
            limit: Number of comments
        """
        url = f"{self.BASE_URL}/r/{subreddit}/comments/{post_id}.json?limit={limit}"
        data = self._get(url)
        
        comments = []
        if len(data) > 1:
            for child in data[1]["data"]["children"]:
                if child["kind"] == "t1":
                    comment = child["data"]
                    comments.append({
                        "id": comment["id"],
                        "author": comment["author"],
                        "body": comment["body"],
                        "score": comment["score"],
                        "created_utc": comment["created_utc"],
                    })
        return comments
    
    def get_subreddit_info(self, subreddit):
        """Get subreddit metadata."""
        url = f"{self.BASE_URL}/r/{subreddit}/about.json"
        data = self._get(url)["data"]
        return {
            "name": data["display_name"],
            "title": data["title"],
            "description": data["public_description"],
            "subscribers": data["subscribers"],
            "active_users": data.get("accounts_active", 0),
            "created_utc": data["created_utc"],
            "nsfw": data["over18"],
        }


# Demo usage
if __name__ == "__main__":
    client = RedditClient()
    
    print("=== Top Python Posts This Week ===\n")
    posts = client.get_subreddit_posts("python", sort="top", limit=5, time_filter="week")
    for post in posts:
        print(f"[{post['score']:>5}] {post['title'][:70]}")
        print(f"        by u/{post['author']} | {post['num_comments']} comments")
        print()
    
    print("\n=== Subreddit Info: r/python ===\n")
    info = client.get_subreddit_info("python")
    print(f"  Subscribers: {info['subscribers']:,}")
    print(f"  Active now: {info['active_users']:,}")
    print(f"  Description: {info['description'][:100]}")
