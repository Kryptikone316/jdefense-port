/*Upgrading Pane for Tower Defense Game by Aaron Fan*/

import javax.swing.JPanel;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.ImageIcon;
import javax.swing.BorderFactory;
import java.awt.FlowLayout;
import java.awt.Color;
import java.awt.Insets;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;

public class UpgradePane extends JPanel implements ActionListener
{
	TowerDefense parent;
	Tower selectedTower=null;
	JPanel[] upCatagories;
	JButton[] upButtons;
	JLabel[][] upCounter;
	JButton sellTower;
	
	public UpgradePane(TowerDefense p)
	{
		parent=p;
		setLayout(new FlowLayout(FlowLayout.CENTER, 0, 0));
		
		upCatagories=new JPanel[3];
		upButtons=new JButton[3];
		upCounter=new JLabel[5][3];
		
		sellTower=new JButton("Sell Tower");
		sellTower.setMargin(new Insets(0,0,0,0));
		sellTower.setActionCommand("3");
		sellTower.setVisible(false);
				
		for (int x=0; x<3; x++)
		{
			upCatagories[x]=new JPanel();
			upButtons[x]=new JButton();
			upButtons[x].setMargin(new Insets(0,0,0,0));
			switch(x)
			{
				case 0:
					upButtons[x].setText("Upgrade Speed");
					upButtons[x].setActionCommand("0");
					break;
				case 1:
					upButtons[x].setText("Upgrade Range");
					upButtons[x].setActionCommand("1");
					break;
				case 2:
					upButtons[x].setText("Upgrade Power");
					upButtons[x].setActionCommand("2");
					break;
			}
			
			for (int y=0; y<5; y++)
			{
				upCounter[y][x]=new JLabel(Images.RED);
				upCounter[y][x].setBorder(BorderFactory.createLineBorder(Color.black));
				upCounter[y][x].setIconTextGap(-38);
				upCatagories[x].add(upCounter[y][x]);
			}
			
			upCatagories[x].add(upButtons[x]);
			upCatagories[x].setLayout(new FlowLayout(FlowLayout.CENTER, 0, 0));
			upCatagories[x].setVisible(false);
			add(upCatagories[x]);
		}
		add(sellTower);
	}
	
	public void actionPerformed(ActionEvent e)
	{
		unselectTower();
		selectedTower=(Tower)e.getSource();
		selectedTower.setSelected(true);
		int[] upgrades=selectedTower.getUpgrades();
		int[][] costs=selectedTower.getCosts();
		
		sellTower.setIcon((ImageIcon)selectedTower.getIcon());
		sellTower.addActionListener(selectedTower);
		sellTower.setVisible(true);
		boolean first;
		
		for (int mod=0; mod<3; mod++)
		{
			first=true;
			upCatagories[mod].setVisible(true);
			for (int x=0; x<5; x++)
			{
				if (x<upgrades[mod])
				{
					upCounter[x][mod].setText("");
					upCounter[x][mod].setIcon(Images.GREEN);
				}
				else
				{
					if (first)
					{
						upCounter[x][mod].setText(Integer.toString(costs[mod][x])+" MU");
						first=false;
					}
					else
						upCounter[x][mod].setText("");
					upCounter[x][mod].setIcon(Images.RED);
				}
			}
			
			upButtons[mod].addActionListener(selectedTower);
		}
		updateButtons();
	}
	
	public void unselectTower()
	{
		if (selectedTower!=null)
		{
			selectedTower.setSelected(false);
			for (int x=0; x<3; x++)
			{
				upButtons[x].removeActionListener(selectedTower);
				upCatagories[x].setVisible(false);
			}
			sellTower.removeActionListener(selectedTower);
			sellTower.setVisible(false);
			selectedTower=null;
		}
	}
	
	public synchronized void updateButtons()
	{
		if (selectedTower!=null)
		{
			int[][] costs=selectedTower.getCosts();
			int[] levels=selectedTower.getUpgrades();
			
			for (int x=0; x<3; x++)
			{
				if (levels[x]==5)
					upButtons[x].setEnabled(false);
				else if (parent.getMoney()<costs[x][levels[x]])
					upButtons[x].setEnabled(false);
				else
					upButtons[x].setEnabled(true);
			}
		}
	}
}