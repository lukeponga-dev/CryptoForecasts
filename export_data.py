import pandas as pd
import io
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import plotly.graph_objects as go

class DataExporter:
    """Export cryptocurrency data in various formats"""
    
    @staticmethod
    def export_to_csv(df, filename_prefix="crypto_data"):
        """Export DataFrame to CSV"""
        if df.empty:
            return None
        
        # Reset index to include date column
        export_df = df.reset_index()
        
        # Create CSV buffer
        csv_buffer = io.StringIO()
        export_df.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()
        
        return csv_data
    
    @staticmethod
    def export_predictions_csv(predictions, dates, current_price, coin_name):
        """Export predictions to CSV"""
        if predictions is None or len(predictions) == 0:
            return None
        
        pred_df = pd.DataFrame({
            'Date': dates,
            'Predicted_Price_USD': predictions,
            'Change_from_Current_Percent': [((p - current_price) / current_price * 100) for p in predictions],
            'Change_from_Current_USD': [p - current_price for p in predictions]
        })
        
        csv_buffer = io.StringIO()
        pred_df.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()
        
        return csv_data
    
    @staticmethod
    def create_pdf_report(coin_info, current_metrics, df, predictions=None, pred_dates=None, 
                         confidence=None, chart_image=None):
        """Create a comprehensive PDF report"""
        
        pdf_buffer = io.BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter,
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        # Container for PDF elements
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1E88E5'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1E88E5'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Title
        title = Paragraph(f"{coin_info['name']} ({coin_info['symbol']}) Analysis Report", title_style)
        elements.append(title)
        
        # Timestamp
        timestamp = Paragraph(
            f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}",
            styles['Normal']
        )
        elements.append(timestamp)
        elements.append(Spacer(1, 20))
        
        # Current Metrics Section
        elements.append(Paragraph("Current Market Metrics", heading_style))
        
        metrics_data = [
            ['Metric', 'Value'],
            ['Current Price', f"${current_metrics.get('price', 0):,.2f}"],
            ['24h Change', f"{current_metrics.get('change_24h', 0):.2f}%"],
            ['24h Volume', f"${current_metrics.get('volume', 0)/1e9:.2f}B" if current_metrics.get('volume', 0) > 1e9 else f"${current_metrics.get('volume', 0)/1e6:.2f}M"],
            ['Market Cap', f"${current_metrics.get('market_cap', 0)/1e9:.2f}B" if current_metrics.get('market_cap', 0) > 1e9 else f"${current_metrics.get('market_cap', 0)/1e6:.2f}M"],
        ]
        
        metrics_table = Table(metrics_data, colWidths=[3*inch, 3*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E88E5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(metrics_table)
        elements.append(Spacer(1, 20))
        
        # Technical Indicators
        if not df.empty:
            elements.append(Paragraph("Technical Indicators", heading_style))
            
            latest = df.iloc[-1]
            indicators_data = [
                ['Indicator', 'Value'],
                ['RSI (14)', f"{latest.get('RSI', 0):.2f}" if 'RSI' in df.columns and not pd.isna(latest.get('RSI')) else 'N/A'],
                ['SMA (20)', f"${latest.get('SMA_20', 0):,.2f}" if 'SMA_20' in df.columns and not pd.isna(latest.get('SMA_20')) else 'N/A'],
                ['SMA (50)', f"${latest.get('SMA_50', 0):,.2f}" if 'SMA_50' in df.columns and not pd.isna(latest.get('SMA_50')) else 'N/A'],
                ['MACD', f"{latest.get('MACD', 0):.4f}" if 'MACD' in df.columns and not pd.isna(latest.get('MACD')) else 'N/A'],
                ['Bollinger Upper', f"${latest.get('BB_Upper', 0):,.2f}" if 'BB_Upper' in df.columns and not pd.isna(latest.get('BB_Upper')) else 'N/A'],
                ['Bollinger Lower', f"${latest.get('BB_Lower', 0):,.2f}" if 'BB_Lower' in df.columns and not pd.isna(latest.get('BB_Lower')) else 'N/A'],
            ]
            
            indicators_table = Table(indicators_data, colWidths=[3*inch, 3*inch])
            indicators_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E88E5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(indicators_table)
            elements.append(Spacer(1, 20))
        
        # Predictions Section
        if predictions is not None and len(predictions) > 0:
            elements.append(PageBreak())
            elements.append(Paragraph("Price Predictions", heading_style))
            
            pred_summary = [
                ['Metric', 'Value'],
                ['Forecast Horizon', f"{len(predictions)} days"],
                ['Current Price', f"${current_metrics.get('price', 0):,.2f}"],
                ['Predicted Price', f"${predictions[-1]:,.2f}"],
                ['Expected Change', f"{((predictions[-1] - current_metrics.get('price', 0)) / current_metrics.get('price', 0) * 100):+.2f}%"],
                ['Confidence', f"{confidence:.1f}%" if confidence else 'N/A'],
            ]
            
            pred_table = Table(pred_summary, colWidths=[3*inch, 3*inch])
            pred_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF6B35')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(pred_table)
            elements.append(Spacer(1, 20))
            
            # Detailed predictions table
            if pred_dates is not None:
                elements.append(Paragraph("Detailed Forecast", heading_style))
                
                detailed_data = [['Date', 'Predicted Price', 'Change from Current']]
                for date, pred_price in zip(pred_dates[:min(10, len(pred_dates))], predictions[:min(10, len(predictions))]):
                    change = ((pred_price - current_metrics.get('price', 0)) / current_metrics.get('price', 0) * 100)
                    detailed_data.append([
                        date.strftime('%Y-%m-%d'),
                        f"${pred_price:,.2f}",
                        f"{change:+.2f}%"
                    ])
                
                detailed_table = Table(detailed_data, colWidths=[2*inch, 2*inch, 2*inch])
                detailed_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E88E5')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                elements.append(detailed_table)
        
        # Footer
        elements.append(Spacer(1, 30))
        footer = Paragraph(
            "<i>Disclaimer: This report is for informational purposes only and does not constitute financial advice. "
            "Cryptocurrency investments carry significant risks. Always do your own research before investing.</i>",
            styles['Italic']
        )
        elements.append(footer)
        
        # Build PDF
        doc.build(elements)
        pdf_data = pdf_buffer.getvalue()
        pdf_buffer.close()
        
        return pdf_data
