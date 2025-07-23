import React from 'react';

interface AvatarProps {
  user: any;
  size?: 'sm' | 'md' | 'lg';
}

const Avatar: React.FC<AvatarProps> = ({ user, size = 'md' }) => {
  const sizeClasses = {
    sm: 'w-8 h-8',
    md: 'w-12 h-12',
    lg: 'w-16 h-16'
  };

  const textSizes = {
    sm: 'text-sm',
    md: 'text-lg',
    lg: 'text-xl'
  };

  // Generate a consistent color based on user ID
  const getAvatarColor = (userId: number) => {
    const colors = [
      'bg-red-500', 'bg-blue-500', 'bg-green-500', 'bg-yellow-500',
      'bg-purple-500', 'bg-pink-500', 'bg-indigo-500', 'bg-teal-500'
    ];
    return colors[userId % colors.length];
  };

  // Generate initials from name
  const getInitials = (firstName: string, lastName?: string) => {
    const first = firstName.charAt(0).toUpperCase();
    const last = lastName ? lastName.charAt(0).toUpperCase() : '';
    return first + last;
  };

  if (!user) {
    return (
      <div className={`${sizeClasses[size]} rounded-full bg-gray-500 flex items-center justify-center`}>
        <span className={`${textSizes[size]} text-white font-bold`}>?</span>
      </div>
    );
  }

  // If user has a photo URL, use it
  if (user.photo_url) {
    return (
      <img
        src={user.photo_url}
        alt={`${user.first_name} ${user.last_name || ''}`}
        className={`${sizeClasses[size]} rounded-full object-cover border-2 border-casino-gold/30`}
      />
    );
  }

  // Otherwise, generate an avatar with initials
  return (
    <div className={`${sizeClasses[size]} rounded-full ${getAvatarColor(user.id)} flex items-center justify-center border-2 border-casino-gold/30`}>
      <span className={`${textSizes[size]} text-white font-bold`}>
        {getInitials(user.first_name, user.last_name)}
      </span>
    </div>
  );
};

export default Avatar; 