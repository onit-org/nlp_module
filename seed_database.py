#!/usr/bin/env python3
"""
Database seeder script for the matching platform
Populates the database with sample requirements and providers
"""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal, Requirement, Provider
from schemas import Category, Location, Priority, ExperienceLevel, Availability

def create_sample_providers():
    """Create sample provider data"""
    return [
        {
            "name": "Alice Johnson",
            "email": "alice.johnson@email.com",
            "skills": ["React", "Node.js", "MongoDB", "Express", "JavaScript", "TypeScript"],
            "experience_years": 5,
            "location": Location.REMOTE,
            "hourly_rate": 75.0,
            "bio": "Full-stack developer with 5+ years of experience building scalable web applications. Specialized in React and Node.js ecosystems.",
            "rating": 4.8,
            "total_ratings": 24,
            "availability": Availability.AVAILABLE,
            "categories": [Category.WEB_DEVELOPMENT],
            "portfolio_url": "https://alicejohnson.dev",
            "linkedin_url": "https://linkedin.com/in/alicejohnson",
            "github_url": "https://github.com/alicejohnson",
            "languages": ["English", "Spanish"],
            "timezone": "EST",
            "response_time": 2,
            "success_rate": 95.0
        },
        {
            "name": "Bob Chen",
            "email": "bob.chen@email.com",
            "skills": ["Python", "Django", "PostgreSQL", "AWS", "Docker", "Machine Learning"],
            "experience_years": 7,
            "location": Location.HYBRID,
            "hourly_rate": 90.0,
            "bio": "Senior software engineer and data scientist with expertise in Python, machine learning, and cloud architecture.",
            "rating": 4.9,
            "total_ratings": 31,
            "availability": Availability.AVAILABLE,
            "categories": [Category.DATA_SCIENCE, Category.WEB_DEVELOPMENT],
            "portfolio_url": "https://bobchen.tech",
            "linkedin_url": "https://linkedin.com/in/bobchen",
            "github_url": "https://github.com/bobchen",
            "languages": ["English", "Mandarin"],
            "timezone": "PST",
            "response_time": 4,
            "success_rate": 98.0
        },
        {
            "name": "Sarah Williams",
            "email": "sarah.williams@email.com",
            "skills": ["Figma", "Adobe Creative Suite", "UI/UX Design", "Prototyping", "User Research"],
            "experience_years": 4,
            "location": Location.REMOTE,
            "hourly_rate": 60.0,
            "bio": "Creative UI/UX designer passionate about creating intuitive and beautiful user experiences. Expert in design systems and user research.",
            "rating": 4.7,
            "total_ratings": 18,
            "availability": Availability.AVAILABLE,
            "categories": [Category.DESIGN],
            "portfolio_url": "https://sarahwilliams.design",
            "linkedin_url": "https://linkedin.com/in/sarahwilliams",
            "languages": ["English", "French"],
            "timezone": "GMT",
            "response_time": 6,
            "success_rate": 92.0
        },
        {
            "name": "Mike Rodriguez",
            "email": "mike.rodriguez@email.com",
            "skills": ["React Native", "Flutter", "iOS", "Android", "Swift", "Kotlin"],
            "experience_years": 6,
            "location": Location.ON_SITE,
            "hourly_rate": 85.0,
            "bio": "Mobile app developer with 6 years of experience creating cross-platform and native mobile applications.",
            "rating": 4.6,
            "total_ratings": 22,
            "availability": Availability.AVAILABLE,
            "categories": [Category.MOBILE_DEVELOPMENT],
            "portfolio_url": "https://mikerodriguez.mobile",
            "linkedin_url": "https://linkedin.com/in/mikerodriguez",
            "github_url": "https://github.com/mikerodriguez",
            "languages": ["English", "Spanish"],
            "timezone": "CST",
            "response_time": 3,
            "success_rate": 94.0
        },
        {
            "name": "Emma Davis",
            "email": "emma.davis@email.com",
            "skills": ["Content Writing", "SEO", "Social Media Marketing", "Email Marketing", "Analytics"],
            "experience_years": 3,
            "location": Location.REMOTE,
            "hourly_rate": 45.0,
            "bio": "Digital marketing specialist and content writer with a proven track record of increasing brand visibility and engagement.",
            "rating": 4.5,
            "total_ratings": 15,
            "availability": Availability.AVAILABLE,
            "categories": [Category.MARKETING, Category.WRITING],
            "portfolio_url": "https://emmadavis.marketing",
            "linkedin_url": "https://linkedin.com/in/emmadavis",
            "languages": ["English"],
            "timezone": "EST",
            "response_time": 8,
            "success_rate": 88.0
        },
        {
            "name": "David Kim",
            "email": "david.kim@email.com",
            "skills": ["Vue.js", "Laravel", "MySQL", "Redis", "Docker", "Kubernetes"],
            "experience_years": 8,
            "location": Location.REMOTE,
            "hourly_rate": 95.0,
            "bio": "Senior full-stack developer and DevOps engineer with extensive experience in modern web technologies and cloud infrastructure.",
            "rating": 4.9,
            "total_ratings": 28,
            "availability": Availability.AVAILABLE,
            "categories": [Category.WEB_DEVELOPMENT],
            "portfolio_url": "https://davidkim.dev",
            "linkedin_url": "https://linkedin.com/in/davidkim",
            "github_url": "https://github.com/davidkim",
            "languages": ["English", "Korean"],
            "timezone": "PST",
            "response_time": 2,
            "success_rate": 97.0
        },
        {
            "name": "Lisa Thompson",
            "email": "lisa.thompson@email.com",
            "skills": ["Angular", "Spring Boot", "Java", "Microservices", "PostgreSQL", "Docker"],
            "experience_years": 6,
            "location": Location.HYBRID,
            "hourly_rate": 80.0,
            "bio": "Backend developer specializing in Java and microservices architecture. Experienced in building scalable enterprise applications.",
            "rating": 4.7,
            "total_ratings": 20,
            "availability": Availability.AVAILABLE,
            "categories": [Category.WEB_DEVELOPMENT],
            "portfolio_url": "https://lisathompson.tech",
            "linkedin_url": "https://linkedin.com/in/lisathompson",
            "github_url": "https://github.com/lisathompson",
            "languages": ["English"],
            "timezone": "EST",
            "response_time": 4,
            "success_rate": 93.0
        },
        {
            "name": "Alex Patel",
            "email": "alex.patel@email.com",
            "skills": ["WordPress", "PHP", "WooCommerce", "Elementor", "SEO", "E-commerce"],
            "experience_years": 4,
            "location": Location.REMOTE,
            "hourly_rate": 50.0,
            "bio": "WordPress developer and e-commerce specialist with expertise in custom themes, plugins, and online store optimization.",
            "rating": 4.4,
            "total_ratings": 16,
            "availability": Availability.AVAILABLE,
            "categories": [Category.WEB_DEVELOPMENT],
            "portfolio_url": "https://alexpatel.wordpress",
            "linkedin_url": "https://linkedin.com/in/alexpatel",
            "languages": ["English", "Hindi"],
            "timezone": "IST",
            "response_time": 6,
            "success_rate": 90.0
        }
    ]

def create_sample_requirements():
    """Create sample requirement data"""
    return [
        {
            "category": Category.WEB_DEVELOPMENT,
            "skills_needed": ["React", "Node.js", "MongoDB"],
            "budget": 5000.0,
            "location": Location.REMOTE,
            "deadline": datetime.utcnow() + timedelta(days=30),
            "description": "Need a full-stack developer to build a modern web application with React frontend and Node.js backend. The app should include user authentication, real-time features, and a MongoDB database.",
            "priority": Priority.HIGH,
            "experience_level": ExperienceLevel.SENIOR,
            "created_by": "client001",
            "status": "Open"
        },
        {
            "category": Category.MOBILE_DEVELOPMENT,
            "skills_needed": ["React Native", "Firebase", "JavaScript"],
            "budget": 3000.0,
            "location": Location.REMOTE,
            "deadline": datetime.utcnow() + timedelta(days=21),
            "description": "Looking for a mobile app developer to create a cross-platform app for iOS and Android using React Native. The app needs to integrate with Firebase for backend services.",
            "priority": Priority.MEDIUM,
            "experience_level": ExperienceLevel.MID,
            "created_by": "client002",
            "status": "Open"
        },
        {
            "category": Category.DESIGN,
            "skills_needed": ["UI/UX Design", "Figma", "Prototyping"],
            "budget": 2000.0,
            "location": Location.REMOTE,
            "deadline": datetime.utcnow() + timedelta(days=14),
            "description": "Need a UI/UX designer to create wireframes and high-fidelity prototypes for a new SaaS application. Must have experience with Figma and user research.",
            "priority": Priority.HIGH,
            "experience_level": ExperienceLevel.MID,
            "created_by": "client003",
            "status": "Open"
        },
        {
            "category": Category.DATA_SCIENCE,
            "skills_needed": ["Python", "Machine Learning", "Pandas", "Scikit-learn"],
            "budget": 4000.0,
            "location": Location.REMOTE,
            "deadline": datetime.utcnow() + timedelta(days=45),
            "description": "Looking for a data scientist to build a machine learning model for customer segmentation. Experience with Python, pandas, and scikit-learn required.",
            "priority": Priority.MEDIUM,
            "experience_level": ExperienceLevel.SENIOR,
            "created_by": "client004",
            "status": "Open"
        },
        {
            "category": Category.MARKETING,
            "skills_needed": ["Content Writing", "SEO", "Social Media Marketing"],
            "budget": 1500.0,
            "location": Location.REMOTE,
            "deadline": datetime.utcnow() + timedelta(days=10),
            "description": "Need a digital marketing specialist to create content strategy and manage social media presence for a tech startup.",
            "priority": Priority.LOW,
            "experience_level": ExperienceLevel.MID,
            "created_by": "client005",
            "status": "Open"
        }
    ]

def seed_database():
    """Seed the database with sample data"""
    from database import Base, engine
    
    # Create tables first
    print("🏗️  Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        print("🌱 Starting database seeding...")
        
        # Clear existing data
        print("🗑️  Clearing existing data...")
        db.query(Requirement).delete()
        db.query(Provider).delete()
        db.commit()
        
        # Create providers
        print("👥 Creating providers...")
        providers_data = create_sample_providers()
        for provider_data in providers_data:
            provider = Provider(**provider_data)
            db.add(provider)
        db.commit()
        print(f"✅ Created {len(providers_data)} providers")
        
        # Create requirements
        print("📋 Creating requirements...")
        requirements_data = create_sample_requirements()
        for requirement_data in requirements_data:
            requirement = Requirement(**requirement_data)
            db.add(requirement)
        db.commit()
        print(f"✅ Created {len(requirements_data)} requirements")
        
        print("🎉 Database seeding completed successfully!")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
