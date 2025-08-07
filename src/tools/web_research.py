"""Web Research Tool
Provides web browsing, data extraction, and market analysis capabilities for prosperity research.
"""

import requests
import json
import time
import logging
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, urlparse
from pathlib import Path
import subprocess

from .base_tool import BaseTool


class WebResearchTool(BaseTool):
    """Advanced web research tool for market analysis and prosperity opportunities"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.timeout = config.get('timeout', 30)
        self.max_retries = config.get('max_retries', 3)
        self.research_dir = Path(config.get('research_dir', './research'))
        self.research_dir.mkdir(parents=True, exist_ok=True)

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            'name': 'Web Research Tool',
            'description': 'Advanced web research, market analysis, and prosperity opportunity identification',
            'actions': [
                'search_web',
                'analyze_market_trends',
                'scan_investment_opportunities', 
                'research_competitors',
                'extract_financial_data',
                'browse_url',
                'automated_research_session'
            ],
            'features': [
                'web_scraping',
                'market_analysis',
                'financial_data_extraction',
                'competitor_research',
                'investment_scanning',
                'automated_workflows'
            ]
        }

    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        if not self.validate_action(action):
            return {"status": "error", "message": f"Invalid action: {action}"}

        try:
            if action == 'search_web':
                return self._search_web(**kwargs)
            elif action == 'analyze_market_trends':
                return self._analyze_market_trends(**kwargs)
            elif action == 'scan_investment_opportunities':
                return self._scan_investment_opportunities(**kwargs)
            elif action == 'research_competitors':
                return self._research_competitors(**kwargs)
            elif action == 'extract_financial_data':
                return self._extract_financial_data(**kwargs)
            elif action == 'browse_url':
                return self._browse_url(**kwargs)
            elif action == 'automated_research_session':
                return self._automated_research_session(**kwargs)
            else:
                return {"status": "error", "message": f"Unknown action: {action}"}
        except Exception as e:
            return self.handle_error(e, action)

    def _search_web(self, query: str, num_results: int = 10) -> Dict[str, Any]:
        """Search web for prosperity and market opportunities"""
        try:
            # Use DuckDuckGo API for search (no API key required)
            search_url = f"https://api.duckduckgo.com/?q={query}&format=json&no_redirect=1&no_html=1&skip_disambig=1"
            
            response = self.session.get(search_url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            # Extract relevant results
            for item in data.get('RelatedTopics', [])[:num_results]:
                if isinstance(item, dict) and 'Text' in item:
                    results.append({
                        'title': item.get('Text', '').split(' - ')[0] if ' - ' in item.get('Text', '') else item.get('Text', ''),
                        'snippet': item.get('Text', ''),
                        'url': item.get('FirstURL', '')
                    })
            
            # Save research results
            self._save_research_data('web_search', {
                'query': query,
                'results': results,
                'timestamp': time.time()
            })
            
            return {
                'status': 'success',
                'action': 'search_web',
                'query': query,
                'results': results,
                'count': len(results)
            }
            
        except Exception as e:
            return self.handle_error(e, 'search_web')

    def _analyze_market_trends(self, sector: str = 'technology') -> Dict[str, Any]:
        """Analyze market trends for investment opportunities"""
        try:
            # Multi-source trend analysis
            trend_sources = [
                f"market trends {sector} 2024",
                f"investment opportunities {sector}",
                f"{sector} industry growth forecast",
                f"profitable {sector} business models"
            ]
            
            all_insights = []
            for query in trend_sources:
                search_result = self._search_web(query, 5)
                if search_result.get('status') == 'success':
                    all_insights.extend(search_result.get('results', []))
            
            # Analyze and categorize insights
            analysis = {
                'sector': sector,
                'total_sources': len(all_insights),
                'key_trends': self._extract_key_trends(all_insights),
                'investment_signals': self._identify_investment_signals(all_insights),
                'profit_opportunities': self._identify_profit_opportunities(all_insights)
            }
            
            # Save analysis
            self._save_research_data('market_analysis', analysis)
            
            return {
                'status': 'success',
                'action': 'analyze_market_trends',
                'analysis': analysis,
                'raw_data_count': len(all_insights)
            }
            
        except Exception as e:
            return self.handle_error(e, 'analyze_market_trends')

    def _scan_investment_opportunities(self, budget_range: str = 'low') -> Dict[str, Any]:
        """Scan for legal investment opportunities"""
        try:
            investment_queries = [
                f"{budget_range} budget investment opportunities 2024",
                f"passive income streams {budget_range} investment",
                f"profitable side business ideas {budget_range} capital",
                f"digital asset opportunities {budget_range} risk"
            ]
            
            opportunities = []
            for query in investment_queries:
                results = self._search_web(query, 3)
                if results.get('status') == 'success':
                    for result in results.get('results', []):
                        opportunity = self._analyze_opportunity(result)
                        if opportunity:
                            opportunities.append(opportunity)
            
            # Rank opportunities by potential
            ranked_opportunities = self._rank_opportunities(opportunities)
            
            analysis = {
                'budget_range': budget_range,
                'total_opportunities': len(opportunities),
                'top_opportunities': ranked_opportunities[:5],
                'categories': self._categorize_opportunities(opportunities)
            }
            
            self._save_research_data('investment_scan', analysis)
            
            return {
                'status': 'success',
                'action': 'scan_investment_opportunities',
                'analysis': analysis,
                'opportunity_count': len(opportunities)
            }
            
        except Exception as e:
            return self.handle_error(e, 'scan_investment_opportunities')

    def _automated_research_session(self, focus_area: str = 'general_prosperity') -> Dict[str, Any]:
        """Conduct automated research session for prosperity opportunities"""
        try:
            session_results = {
                'focus_area': focus_area,
                'start_time': time.time(),
                'activities': [],
                'insights': [],
                'action_items': []
            }
            
            # Phase 1: Market Trends
            self.logger.info("Phase 1: Analyzing market trends")
            trends = self._analyze_market_trends(focus_area)
            session_results['activities'].append({
                'phase': 'market_trends',
                'status': trends.get('status'),
                'data': trends
            })
            
            # Phase 2: Investment Opportunities  
            self.logger.info("Phase 2: Scanning investment opportunities")
            investments = self._scan_investment_opportunities()
            session_results['activities'].append({
                'phase': 'investment_scan',
                'status': investments.get('status'),
                'data': investments
            })
            
            # Phase 3: Competitor Analysis
            self.logger.info("Phase 3: Researching competitors")
            competitors = self._research_competitors(focus_area)
            session_results['activities'].append({
                'phase': 'competitor_research',
                'status': competitors.get('status'),
                'data': competitors
            })
            
            # Generate insights and action items
            session_results['insights'] = self._generate_session_insights(session_results['activities'])
            session_results['action_items'] = self._generate_action_items(session_results['insights'])
            session_results['end_time'] = time.time()
            session_results['duration'] = session_results['end_time'] - session_results['start_time']
            
            # Save comprehensive session data
            self._save_research_data('research_session', session_results)
            
            return {
                'status': 'success',
                'action': 'automated_research_session',
                'session_data': session_results,
                'insights_count': len(session_results['insights']),
                'action_items_count': len(session_results['action_items'])
            }
            
        except Exception as e:
            return self.handle_error(e, 'automated_research_session')

    def _research_competitors(self, industry: str) -> Dict[str, Any]:
        """Research competitors in specified industry"""
        try:
            competitor_queries = [
                f"top companies {industry} market leaders",
                f"{industry} startup competitors analysis",
                f"successful {industry} business models"
            ]
            
            competitor_data = []
            for query in competitor_queries:
                results = self._search_web(query, 3)
                if results.get('status') == 'success':
                    competitor_data.extend(results.get('results', []))
            
            analysis = {
                'industry': industry,
                'competitors_found': len(competitor_data),
                'key_players': self._extract_key_players(competitor_data),
                'business_models': self._extract_business_models(competitor_data),
                'market_gaps': self._identify_market_gaps(competitor_data)
            }
            
            return {
                'status': 'success',
                'action': 'research_competitors',
                'analysis': analysis
            }
            
        except Exception as e:
            return self.handle_error(e, 'research_competitors')

    def _browse_url(self, url: str, extract_data: bool = True) -> Dict[str, Any]:
        """Browse specific URL and extract relevant data"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            result = {
                'status': 'success',
                'url': url,
                'status_code': response.status_code,
                'content_length': len(response.text)
            }
            
            if extract_data:
                # Basic content extraction
                result['title'] = self._extract_title(response.text)
                result['key_content'] = self._extract_key_content(response.text)
                result['links'] = self._extract_links(response.text, url)
            
            return result
            
        except Exception as e:
            return self.handle_error(e, 'browse_url')

    # Helper methods for data processing
    def _extract_key_trends(self, insights: List[Dict]) -> List[str]:
        """Extract key trends from research data"""
        trends = []
        trend_keywords = ['growth', 'increase', 'rising', 'trending', 'emerging', 'opportunity']
        
        for insight in insights:
            text = insight.get('snippet', '').lower()
            for keyword in trend_keywords:
                if keyword in text:
                    trends.append(insight.get('title', 'Unknown trend'))
                    break
        
        return list(set(trends))[:10]  # Return unique trends, max 10

    def _identify_investment_signals(self, insights: List[Dict]) -> List[str]:
        """Identify investment signals from research data"""
        signals = []
        signal_keywords = ['investment', 'funding', 'revenue', 'profit', 'valuation', 'IPO']
        
        for insight in insights:
            text = insight.get('snippet', '').lower()
            for keyword in signal_keywords:
                if keyword in text:
                    signals.append(f"{keyword.title()} signal: {insight.get('title', 'Unknown')}")
                    break
        
        return signals[:5]

    def _identify_profit_opportunities(self, insights: List[Dict]) -> List[Dict]:
        """Identify specific profit opportunities"""
        opportunities = []
        profit_keywords = ['profitable', 'revenue', 'monetize', 'business model', 'income']
        
        for insight in insights:
            text = insight.get('snippet', '').lower()
            for keyword in profit_keywords:
                if keyword in text:
                    opportunities.append({
                        'title': insight.get('title', 'Unknown opportunity'),
                        'description': insight.get('snippet', ''),
                        'source': insight.get('url', ''),
                        'keyword': keyword
                    })
                    break
        
        return opportunities[:3]

    def _analyze_opportunity(self, result: Dict) -> Optional[Dict]:
        """Analyze individual opportunity for viability"""
        text = result.get('snippet', '').lower()
        
        # Score opportunity based on keywords
        score = 0
        positive_keywords = ['profitable', 'growing', 'opportunity', 'revenue', 'success']
        negative_keywords = ['risky', 'difficult', 'expensive', 'saturated']
        
        for keyword in positive_keywords:
            if keyword in text:
                score += 1
        
        for keyword in negative_keywords:
            if keyword in text:
                score -= 1
        
        if score > 0:
            return {
                'title': result.get('title', ''),
                'description': result.get('snippet', ''),
                'score': score,
                'url': result.get('url', '')
            }
        
        return None

    def _rank_opportunities(self, opportunities: List[Dict]) -> List[Dict]:
        """Rank opportunities by potential"""
        return sorted(opportunities, key=lambda x: x.get('score', 0), reverse=True)

    def _categorize_opportunities(self, opportunities: List[Dict]) -> Dict[str, int]:
        """Categorize opportunities by type"""
        categories = {
            'digital_business': 0,
            'investment': 0,
            'service_business': 0,
            'product_business': 0,
            'other': 0
        }
        
        for opp in opportunities:
            text = opp.get('description', '').lower()
            if any(word in text for word in ['digital', 'online', 'app', 'software']):
                categories['digital_business'] += 1
            elif any(word in text for word in ['invest', 'stock', 'fund', 'portfolio']):
                categories['investment'] += 1
            elif any(word in text for word in ['service', 'consulting', 'freelance']):
                categories['service_business'] += 1
            elif any(word in text for word in ['product', 'sell', 'manufacture']):
                categories['product_business'] += 1
            else:
                categories['other'] += 1
        
        return categories

    def _generate_session_insights(self, activities: List[Dict]) -> List[str]:
        """Generate insights from research session"""
        insights = []
        
        for activity in activities:
            if activity.get('status') == 'success':
                phase = activity.get('phase')
                data = activity.get('data', {})
                
                if phase == 'market_trends':
                    analysis = data.get('analysis', {})
                    if analysis.get('key_trends'):
                        insights.append(f"Market trends identified: {len(analysis['key_trends'])} key trends in {analysis.get('sector', 'target sector')}")
                
                elif phase == 'investment_scan':
                    analysis = data.get('analysis', {})
                    if analysis.get('total_opportunities', 0) > 0:
                        insights.append(f"Investment opportunities: {analysis['total_opportunities']} opportunities identified")
                
                elif phase == 'competitor_research':
                    analysis = data.get('analysis', {})
                    if analysis.get('competitors_found', 0) > 0:
                        insights.append(f"Competitive landscape: {analysis['competitors_found']} competitors analyzed")
        
        return insights

    def _generate_action_items(self, insights: List[str]) -> List[str]:
        """Generate actionable items from insights"""
        action_items = []
        
        if any('market trends' in insight.lower() for insight in insights):
            action_items.append("Deep dive into top 3 identified market trends")
        
        if any('investment opportunities' in insight.lower() for insight in insights):
            action_items.append("Evaluate top-ranked investment opportunities for feasibility")
        
        if any('competitive landscape' in insight.lower() for insight in insights):
            action_items.append("Analyze competitor strategies for market differentiation")
        
        # Always add general prosperity actions
        action_items.extend([
            "Create detailed business plan for most promising opportunity",
            "Set up monitoring system for identified trends",
            "Schedule follow-up research session in 1 week"
        ])
        
        return action_items

    def _extract_key_players(self, competitor_data: List[Dict]) -> List[str]:
        """Extract key players from competitor data"""
        players = []
        for data in competitor_data:
            title = data.get('title', '')
            # Simple extraction - look for company names in titles
            if any(word in title.lower() for word in ['company', 'corp', 'inc', 'ltd']):
                players.append(title)
        return players[:5]

    def _extract_business_models(self, competitor_data: List[Dict]) -> List[str]:
        """Extract business models from competitor data"""
        models = []
        model_keywords = ['subscription', 'freemium', 'marketplace', 'saas', 'e-commerce']
        
        for data in competitor_data:
            text = data.get('snippet', '').lower()
            for keyword in model_keywords:
                if keyword in text:
                    models.append(keyword.title())
        
        return list(set(models))

    def _identify_market_gaps(self, competitor_data: List[Dict]) -> List[str]:
        """Identify potential market gaps"""
        gaps = [
            "Underserved customer segments",
            "Technology integration opportunities", 
            "Pricing model innovations",
            "Geographic expansion potential"
        ]
        return gaps[:3]  # Return top 3 generic gaps

    def _extract_title(self, html_content: str) -> str:
        """Extract title from HTML content"""
        import re
        title_match = re.search(r'<title[^>]*>([^<]+)</title>', html_content, re.IGNORECASE)
        return title_match.group(1) if title_match else "Unknown Title"

    def _extract_key_content(self, html_content: str) -> str:
        """Extract key content from HTML"""
        # Simple text extraction - remove HTML tags
        import re
        text = re.sub(r'<[^>]+>', '', html_content)
        # Return first 500 characters
        return text[:500].strip()

    def _extract_links(self, html_content: str, base_url: str) -> List[str]:
        """Extract links from HTML content"""
        import re
        links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', html_content)
        # Convert relative URLs to absolute
        absolute_links = []
        for link in links[:10]:  # Limit to 10 links
            if link.startswith('http'):
                absolute_links.append(link)
            else:
                absolute_links.append(urljoin(base_url, link))
        return absolute_links

    def _save_research_data(self, research_type: str, data: Dict[str, Any]) -> None:
        """Save research data to file"""
        try:
            filename = f"{research_type}_{int(time.time())}.json"
            filepath = self.research_dir / filename
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            self.logger.info(f"Research data saved to {filepath}")
        except Exception as e:
            self.logger.error(f"Failed to save research data: {e}")