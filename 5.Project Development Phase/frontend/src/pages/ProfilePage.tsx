import { useForm } from 'react-hook-form';
import { User, Lock } from 'lucide-react';
import toast from 'react-hot-toast';
import { useAuth } from '../context/AuthContext';
import { authService } from '../services/authService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card } from '../components/ui/Card';

interface ProfileForm {
  fullName: string;
  phone: string;
}

interface PasswordForm {
  currentPassword: string;
  newPassword: string;
  confirmPassword: string;
}

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const { register: registerProfile, handleSubmit: handleProfile, formState: { errors: profileErrors } } = useForm<ProfileForm>({
    defaultValues: { fullName: user?.full_name || '', phone: user?.phone || '' },
  });
  const { register: registerPass, handleSubmit: handlePass, formState: { errors: passErrors }, reset: resetPass } = useForm<PasswordForm>();

  const onProfileSubmit = async (data: ProfileForm) => {
    try {
      await authService.updateProfile(data.fullName);
      await refreshUser();
      toast.success('Profile updated');
    } catch {
      toast.error('Failed to update profile');
    }
  };

  const onPasswordSubmit = async (data: PasswordForm) => {
    try {
      await authService.changePassword(data.currentPassword, data.newPassword);
      resetPass();
      toast.success('Password changed');
    } catch {
      toast.error('Current password is incorrect');
    }
  };

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <User className="text-blue-600" size={28} />
          Profile
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Manage your account settings</p>
      </div>

      <Card title="Personal Information">
        <form onSubmit={handleProfile(onProfileSubmit)} className="space-y-4">
          <div className="flex items-center gap-4 mb-6">
            <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center text-white text-2xl font-bold">
              {user?.full_name?.charAt(0) || 'U'}
            </div>
            <div>
              <p className="font-medium text-gray-900 dark:text-white">{user?.full_name}</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">{user?.email}</p>
              <span className="inline-block mt-1 px-2 py-0.5 text-xs font-medium bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400 rounded-full">
                {user?.role}
              </span>
            </div>
          </div>

          <Input
            label="Full Name"
            error={profileErrors.fullName?.message}
            {...registerProfile('fullName', { required: 'Name is required' })}
          />
          <Input
            label="Phone"
            {...registerProfile('phone')}
          />
          <Button type="submit">Save Changes</Button>
        </form>
      </Card>

      <Card title="Change Password">
        <form onSubmit={handlePass(onPasswordSubmit)} className="space-y-4">
          <Input
            label="Current Password"
            type="password"
            error={passErrors.currentPassword?.message}
            {...registerPass('currentPassword', { required: 'Required' })}
          />
          <Input
            label="New Password"
            type="password"
            error={passErrors.newPassword?.message}
            {...registerPass('newPassword', { required: 'Required', minLength: { value: 8, message: 'Min 8 characters' } })}
          />
          <Input
            label="Confirm New Password"
            type="password"
            error={passErrors.confirmPassword?.message}
            {...registerPass('confirmPassword', { required: 'Required' })}
          />
          <Button type="submit" variant="secondary">
            <Lock size={16} className="mr-2" />
            Update Password
          </Button>
        </form>
      </Card>
    </div>
  );
}
