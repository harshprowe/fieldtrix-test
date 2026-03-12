#!/usr/bin/env python
"""
Script to create test user accounts for all organizations and role levels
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

# Map organization slugs to email prefixes
ORG_MAPPING = {
    'cipla': 'cipla',
    'zydus': 'zydus',
    'sun-pharma': 'sun',
    'lupin': 'lupin',
    'drrl': 'drrl',
    'aurobindo': 'aurobindo',
    'cadila': 'cadila',
    'intas': 'intas',
}

def create_users_for_org(org):
    """Create test users for a specific organization"""
    print(f'\n{"="*60}')
    print(f'Setting up organization: {org.name} ({org.slug})')
    print(f'{"="*60}')
    
    # Get roles by level
    role_map = {}
    for level in [1, 2, 3, 4, 5]:
        role = db.session.query(Role).filter_by(level=level).first()
        if role:
            role_map[level] = role
        else:
            print(f'ERROR: Role L{level} not found')
            return False
    
    # Get email prefix
    email_prefix = ORG_MAPPING.get(org.slug, org.slug)
    
    # Define users to create
    role_names = {
        1: ('National', 'Sales Head', 'nsh'),
        2: ('Zonal', 'Manager', 'zm'),
        3: ('Regional', 'Manager', 'rm'),
        4: ('Area', 'Manager', 'asm'),
        5: ('Sales/Territory', 'Officer', 'tso'),
    }
    
    users_data = []
    for level in [1, 2, 3, 4, 5]:
        first_name, last_name, prefix = role_names[level]
        email = f'{prefix}.{email_prefix}@pharma.com'
        users_data.append((email, first_name, last_name, level))
    
    password = 'password123'
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(12)).decode('utf-8')
    
    created_users = {}
    
    for email, first_name, last_name, level in users_data:
        # Check if user exists
        existing = db.session.query(User).filter_by(email=email, org_id=org.id).first()
        if existing:
            print(f'  ✓ User {email} already exists')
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
        print(f'  ✓ Created: {email} (L{level})')
    
    # Set manager relationships (hierarchy)
    if len(created_users) >= 5:
        created_users[2].manager_id = created_users[1].id
        created_users[3].manager_id = created_users[2].id
        created_users[4].manager_id = created_users[3].id
        created_users[5].manager_id = created_users[4].id
    
    db.session.commit()
    
    print(f'\n  Login Credentials for {org.name}:')
    for level in [1, 2, 3, 4, 5]:
        if level in created_users:
            user = created_users[level]
            print(f'    L{level}: {user.email} / password123')
    
    return True

with app.app_context():
    try:
        print('🔍 Fetching all organizations...')
        all_orgs = db.session.query(Organization).filter(
            Organization.slug.in_(ORG_MAPPING.keys())
        ).all()
        
        if not all_orgs:
            print('ERROR: No pharma organizations found')
            print('Available organizations:')
            for o in db.session.query(Organization).all():
                print(f'  - {o.name} (slug: {o.slug})')
            sys.exit(1)
        
        print(f'✓ Found {len(all_orgs)} organizations\n')
        
        # Create users for each organization
        for org in all_orgs:
            create_users_for_org(org)
        
        print(f'\n{"="*60}')
        print('✅ ALL ORGANIZATIONS SET UP SUCCESSFULLY!')
        print(f'{"="*60}')
        
    except Exception as e:
        print(f'ERROR: {str(e)}')
        import traceback
        traceback.print_exc()
        sys.exit(1)

