#!/usr/bin/env python
"""
Script to create test user accounts for each role level
"""
import os
import sys
import uuid

os.environ['FLASK_APP'] = 'run'

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.organization import Organization
from app.models.role import Role
import bcrypt

app = create_app()

with app.app_context():
    try:
        # Get the organization
        org = db.session.query(Organization).filter_by(slug='myco').first()
        if not org:
            print('ERROR: Organization "myco" not found')
            print('Available organizations:')
            all_orgs = db.session.query(Organization).all()
            for o in all_orgs:
                print(f'  - {o.name} (slug: {o.slug})')
            sys.exit(1)
        
        print(f'✓ Organization found: {org.name} (ID: {org.id})')
        
        # Get roles by level
        role_map = {}
        for level in [1, 2, 3, 4, 5]:
            role = db.session.query(Role).filter_by(level=level).first()
            if role:
                role_map[level] = role
                print(f'✓ Role L{level}: {role.name}')
            else:
                print(f'ERROR: Role L{level} not found')
                sys.exit(1)
        
        # Define users to create
        users_data = [
            ('national@camco.com', 'National', 'Sales Head', 1),
            ('zonal@camco.com', 'Zonal', 'Manager', 2),
            ('regional@camco.com', 'Regional', 'Manager', 3),
            ('area@camco.com', 'Area', 'Manager', 4),
            ('sales@camco.com', 'Sales', 'Representative', 5),
        ]
        
        password = 'pass@123'
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(12)).decode('utf-8')
        
        created_users = {}
        
        for email, first_name, last_name, level in users_data:
            # Check if user exists
            existing = db.session.query(User).filter_by(email=email, org_id=org.id).first()
            if existing:
                print(f'✓ User {email} already exists (ID: {existing.id})')
                created_users[level] = existing
                continue
            
            # Create new user with UUID ID
            user_id = uuid.uuid4()
            user = User(
                id=user_id,
                org_id=org.id,
                role_id=role_map[level].id,
                email=email,
                password_hash=password_hash,
                first_name=first_name,
                last_name=last_name,
                is_active=True
            )
            db.session.add(user)
            db.session.flush()
            created_users[level] = user
            print(f'✓ Created user: {email} (Level {level}, ID: {user_id})')
        
        # Set manager relationships (hierarchy)
        if len(created_users) == 5:
            # L2 reports to L1
            created_users[2].manager_id = created_users[1].id
            print(f'  └─ {created_users[2].email} (L2) → {created_users[1].email} (L1)')
            
            # L3 reports to L2
            created_users[3].manager_id = created_users[2].id
            print(f'  └─ {created_users[3].email} (L3) → {created_users[2].email} (L2)')
            
            # L4 reports to L3
            created_users[4].manager_id = created_users[3].id
            print(f'  └─ {created_users[4].email} (L4) → {created_users[3].email} (L3)')
            
            # L5 reports to L4
            created_users[5].manager_id = created_users[4].id
            print(f'  └─ {created_users[5].email} (L5) → {created_users[4].email} (L4)')
        
        db.session.commit()
        print('\n✅ All users created successfully!')
        print('\nLogin Credentials:')
        for level in [1, 2, 3, 4, 5]:
            if level in created_users:
                user = created_users[level]
                print(f'  L{level}: {user.email} / pass@123')
    
    except Exception as e:
        print(f'ERROR: {str(e)}')
        import traceback
        traceback.print_exc()
        sys.exit(1)

